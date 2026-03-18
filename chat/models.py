from django.db import models
from django.contrib.auth import get_user_model
from cryptography.fernet import Fernet
import base64
import os

User = get_user_model()


class Conversation(models.Model):
    """Model for conversations (direct or group)."""
    
    CONVERSATION_TYPES = [
        ('direct', 'Direct Message'),
        ('group', 'Group Chat'),
    ]

    name = models.CharField(max_length=255, null=True, blank=True)
    conversation_type = models.CharField(max_length=10, choices=CONVERSATION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    # For group chats
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_conversations')
    description = models.TextField(null=True, blank=True)
    avatar = models.ImageField(upload_to='conversation_avatars/', null=True, blank=True)
    
    # Group settings
    is_private = models.BooleanField(default=False)  # For group chats
    max_participants = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        if self.conversation_type == 'direct':
            participants = self.participants.all()
            if len(participants) == 2:
                return f"Chat: {participants[0].user.username} & {participants[1].user.username}"
        return f"Conversation: {self.name or 'Unnamed'}"

    def get_display_name(self, user):
        """Get display name for conversation from user's perspective."""
        if self.conversation_type == 'direct':
            other_participant = self.participants.exclude(user=user).first()
            if other_participant:
                return other_participant.contact_of.filter(user=user).first().nickname or other_participant.user.username
        return self.name or "Group Chat"


class ConversationParticipant(models.Model):
    """Model for conversation participants."""
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('member', 'Member'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    # Notification settings
    is_muted = models.BooleanField(default=False)
    last_read_message = models.ForeignKey('Message', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ['conversation', 'user']

    def __str__(self):
        return f"{self.user.username} in {self.conversation.name or 'Conversation'}"


class Message(models.Model):
    """Model for messages in conversations."""
    
    MESSAGE_TYPES = [
        ('text', 'Text Message'),
        ('file', 'File'),
        ('image', 'Image'),
        ('voice', 'Voice Message'),
        ('video', 'Video Message'),
        ('system', 'System Message'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()  # Encrypted content
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    
    # Encryption fields
    encrypted_key = models.TextField()  # Encrypted symmetric key for E2E
    iv = models.CharField(max_length=32)  # Initialization vector
    
    timestamp = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)
    edited_at = models.DateTimeField(null=True, blank=True)
    
    # File attachments
    file_url = models.URLField(null=True, blank=True)
    file_name = models.CharField(max_length=255, null=True, blank=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)
    file_type = models.CharField(max_length=50, null=True, blank=True)
    
    # Reply functionality
    reply_to = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='replies')
    
    # Message status
    is_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['conversation', 'timestamp']),
            models.Index(fields=['sender']),
        ]

    def __str__(self):
        return f"Message from {self.sender.username} in {self.conversation.name or 'Conversation'}"

    def encrypt_content(self, content, symmetric_key):
        """Encrypt message content with symmetric key."""
        f = Fernet(symmetric_key)
        encrypted_content = f.encrypt(content.encode())
        self.content = encrypted_content.decode()
        # Generate IV for this message
        self.iv = base64.urlsafe_b64encode(os.urandom(24)).decode()[:32]
        self.save()

    def decrypt_content(self, symmetric_key):
        """Decrypt message content with symmetric key."""
        try:
            f = Fernet(symmetric_key)
            decrypted_content = f.decrypt(self.content.encode())
            return decrypted_content.decode()
        except Exception:
            return "[Encrypted content]"


class MessageReaction(models.Model):
    """Model for message reactions."""
    
    REACTION_TYPES = [
        ('❤️', 'Heart'),
        ('👍', 'Thumbs Up'),
        ('😂', 'Laugh'),
        ('😮', 'Wow'),
        ('😢', 'Sad'),
        ('😡', 'Angry'),
    ]

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    reaction = models.CharField(max_length=10, choices=REACTION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['message', 'user', 'reaction']

    def __str__(self):
        return f"{self.user.username} {self.reaction} on message"


class TypingIndicator(models.Model):
    """Model for typing indicators in conversations."""
    
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_typing = models.BooleanField(default=False)
    last_seen = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['conversation', 'user']

    def __str__(self):
        return f"{self.user.username} typing in {self.conversation.name or 'Conversation'}"

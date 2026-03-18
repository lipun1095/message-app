from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Conversation, Message, ConversationParticipant, MessageReaction, TypingIndicator

User = get_user_model()


class UserMinimalSerializer(serializers.ModelSerializer):
    """Minimal user serializer for chat messages."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'avatar', 'is_online']


class ConversationParticipantSerializer(serializers.ModelSerializer):
    """Serializer for conversation participants."""
    
    user_details = UserMinimalSerializer(source='user', read_only=True)
    
    class Meta:
        model = ConversationParticipant
        fields = ['id', 'user', 'user_details', 'role', 'joined_at', 'is_active', 'is_muted']
        read_only_fields = ['id', 'joined_at']


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for conversations."""
    
    participants_details = ConversationParticipantSerializer(
        source='participants', many=True, read_only=True
    )
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'name', 'conversation_type', 'created_at', 'updated_at',
            'is_active', 'creator', 'description', 'avatar', 'is_private',
            'max_participants', 'participants_details', 'last_message', 'unread_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_last_message(self, obj):
        """Get the last message in the conversation."""
        last_message = obj.messages.first()  # Ordered by timestamp ascending
        if last_message:
            return MessageSerializer(last_message).data
        return None
    
    def get_unread_count(self, obj):
        """Get unread message count for the current user."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            participant = obj.participants.filter(user=request.user).first()
            if participant and participant.last_read_message:
                return obj.messages.filter(
                    timestamp__gt=participant.last_read_message.timestamp
                ).count()
        return obj.messages.count()


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for messages."""
    
    sender_details = UserMinimalSerializer(source='sender', read_only=True)
    reply_to_details = serializers.SerializerMethodField()
    reactions = serializers.SerializerMethodField()
    decrypted_content = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'sender_details', 'content',
            'decrypted_content', 'message_type', 'encrypted_key', 'iv', 
            'timestamp', 'is_deleted', 'edited_at', 'file_url', 'file_name', 
            'file_size', 'file_type', 'reply_to', 'reply_to_details', 'is_edited', 'reactions'
        ]
        read_only_fields = [
            'id', 'sender', 'timestamp', 'edited_at', 'is_edited'
        ]
    
    def get_decrypted_content(self, obj):
        """Get decrypted message content."""
        try:
            # If content is empty, return empty string
            if not obj.content:
                return ""
            
            # Check if content is encrypted (starts with gAAAA for Fernet encryption)
            if obj.content.startswith('gAAAA'):
                # This is an old encrypted message - for development, return a placeholder
                # In production, you would implement proper decryption
                return "[Legacy encrypted message]"
            else:
                # This is a new unencrypted message or already decrypted
                return obj.content
        except Exception as e:
            # Log the error for debugging
            print(f"Error decrypting message {obj.id}: {e}")
            return obj.content or "[Error decrypting message]"
    
    def get_reply_to_details(self, obj):
        """Get details of the message being replied to."""
        if obj.reply_to:
            return MessageSerializer(obj.reply_to).data
        return None
    
    def get_reactions(self, obj):
        """Get all reactions for this message."""
        reactions = {}
        for reaction in obj.reactions.all():
            if reaction.reaction not in reactions:
                reactions[reaction.reaction] = []
            reactions[reaction.reaction].append({
                'user_id': reaction.user.id,
                'username': reaction.user.username
            })
        return reactions


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating messages."""
    
    class Meta:
        model = Message
        fields = [
            'content', 'message_type', 'file_url', 'file_name',
            'file_size', 'file_type', 'reply_to'
        ]
    
    def create(self, validated_data):
        # For development, store content without encryption
        # In production, you would implement proper E2E encryption
        validated_data['encrypted_key'] = 'development_mode_no_encryption'
        validated_data['iv'] = 'development_mode_no_iv'
        
        return super().create(validated_data)


class MessageReactionSerializer(serializers.ModelSerializer):
    """Serializer for message reactions."""
    
    user_details = UserMinimalSerializer(source='user', read_only=True)
    
    class Meta:
        model = MessageReaction
        fields = ['id', 'message', 'user', 'user_details', 'reaction', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class TypingIndicatorSerializer(serializers.ModelSerializer):
    """Serializer for typing indicators."""
    
    user_details = UserMinimalSerializer(source='user', read_only=True)
    
    class Meta:
        model = TypingIndicator
        fields = ['id', 'conversation', 'user', 'user_details', 'is_typing', 'last_seen']
        read_only_fields = ['id', 'user', 'last_seen']


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating conversations."""
    
    participant_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True
    )
    
    class Meta:
        model = Conversation
        fields = [
            'name', 'conversation_type', 'description', 'is_private',
            'max_participants', 'participant_ids'
        ]
    
    def create(self, validated_data):
        participant_ids = validated_data.pop('participant_ids', [])
        
        conversation = super().create(validated_data)
        
        # Add creator as participant
        creator = self.context['request'].user
        ConversationParticipant.objects.create(
            conversation=conversation,
            user=creator,
            role='admin'
        )
        
        # Add other participants
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        for user_id in participant_ids:
            try:
                user = User.objects.get(id=user_id)
                ConversationParticipant.objects.create(
                    conversation=conversation,
                    user=user,
                    role='member'
                )
            except User.DoesNotExist:
                continue
        
        return conversation

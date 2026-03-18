from django.contrib.auth.models import AbstractUser
from django.db import models
from cryptography.fernet import Fernet
import base64


class User(AbstractUser):
    """Custom user model for the messaging application."""
    
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(auto_now=True)
    public_key = models.TextField(null=True, blank=True)  # For E2E encryption
    private_key_encrypted = models.TextField(null=True, blank=True)
    preferences = models.JSONField(default=dict)
    
    # Additional fields
    bio = models.TextField(max_length=500, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Privacy settings
    show_last_seen = models.BooleanField(default=True)
    show_online_status = models.BooleanField(default=True)
    allow_messages_from = models.CharField(
        max_length=10,
        choices=[
            ('everyone', 'Everyone'),
            ('contacts', 'Contacts Only'),
            ('nobody', 'Nobody'),
        ],
        default='everyone'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.username
    
    def encrypt_private_key(self, private_key, password):
        """Encrypt private key with user's password."""
        key = base64.urlsafe_b64encode(password.encode()[:32].ljust(32, b'0'))
        f = Fernet(key)
        encrypted_key = f.encrypt(private_key.encode())
        self.private_key_encrypted = encrypted_key.decode()
        self.save()
    
    def decrypt_private_key(self, password):
        """Decrypt private key with user's password."""
        if not self.private_key_encrypted:
            return None
        key = base64.urlsafe_b64encode(password.encode()[:32].ljust(32, b'0'))
        f = Fernet(key)
        try:
            decrypted_key = f.decrypt(self.private_key_encrypted.encode())
            return decrypted_key.decode()
        except Exception:
            return None


class UserBlock(models.Model):
    """Model for blocking users."""
    blocker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocked_users')
    blocked = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocked_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['blocker', 'blocked']
    
    def __str__(self):
        return f"{self.blocker.username} blocked {self.blocked.username}"


class Contact(models.Model):
    """Model for user contacts/friends."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contacts')
    contact = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contact_of')
    nickname = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'contact']
    
    def __str__(self):
        return f"{self.user.username} -> {self.contact.username}"

from django.db import models
from django.contrib.auth import get_user_model
from chat.models import Conversation
import uuid
import os

User = get_user_model()


def get_file_upload_path(instance, filename):
    """Generate unique file path for uploaded files."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('files', str(instance.conversation.id), filename)


class FileUpload(models.Model):
    """Model for file uploads in conversations."""
    
    FILE_TYPES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('document', 'Document'),
        ('archive', 'Archive'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='files')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # File information
    file = models.FileField(upload_to=get_file_upload_path)
    original_filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10, choices=FILE_TYPES)
    mime_type = models.CharField(max_length=100)
    file_size = models.PositiveIntegerField()  # in bytes
    
    # File metadata
    width = models.PositiveIntegerField(null=True, blank=True)  # For images/videos
    height = models.PositiveIntegerField(null=True, blank=True)  # For images/videos
    duration = models.PositiveIntegerField(null=True, blank=True)  # For audio/video in seconds
    
    # Processing status
    is_processed = models.BooleanField(default=False)
    thumbnail = models.ImageField(upload_to='thumbnails/', null=True, blank=True)
    
    # Encryption
    is_encrypted = models.BooleanField(default=False)
    encryption_key = models.TextField(null=True, blank=True)
    
    # Access control
    is_public = models.BooleanField(default=False)  # If true, anyone in conversation can access
    download_count = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['uploaded_by']),
        ]

    def __str__(self):
        return f"{self.original_filename} in {self.conversation.name or 'Conversation'}"

    @property
    def file_size_display(self):
        """Return human-readable file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.file_size < 1024.0:
                return f"{self.file_size:.1f} {unit}"
            self.file_size /= 1024.0
        return f"{self.file_size:.1f} TB"

    def get_file_url(self):
        """Get secure file URL."""
        if self.file:
            return self.file.url
        return None


class FileShare(models.Model):
    """Model for sharing files with external users."""
    
    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='shares')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE)
    share_token = models.UUIDField(default=uuid.uuid4, unique=True)
    
    # Share settings
    expires_at = models.DateTimeField(null=True, blank=True)
    max_downloads = models.PositiveIntegerField(null=True, blank=True)
    download_count = models.PositiveIntegerField(default=0)
    
    # Password protection
    is_password_protected = models.BooleanField(default=False)
    password_hash = models.CharField(max_length=128, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Share of {self.file.original_filename} by {self.shared_by.username}"


class FileProcessingJob(models.Model):
    """Model for tracking file processing jobs."""
    
    JOB_TYPES = [
        ('thumbnail', 'Thumbnail Generation'),
        ('transcode', 'Video Transcoding'),
        ('compress', 'Image Compression'),
        ('extract_metadata', 'Metadata Extraction'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='processing_jobs')
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Job details
    parameters = models.JSONField(default=dict)
    result = models.JSONField(default=dict)
    error_message = models.TextField(null=True, blank=True)
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_type} for {self.file.original_filename} - {self.status}"


class FileQuota(models.Model):
    """Model for tracking user file quotas."""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Quota limits (in bytes)
    total_quota = models.PositiveBigIntegerField(default=1073741824)  # 1GB default
    used_quota = models.PositiveBigIntegerField(default=0)
    
    # File count limits
    max_files = models.PositiveIntegerField(default=1000)
    file_count = models.PositiveIntegerField(default=0)
    
    # Reset settings
    quota_reset_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Quota for {self.user.username}"

    @property
    def quota_percentage(self):
        """Return percentage of quota used."""
        if self.total_quota == 0:
            return 0
        return (self.used_quota / self.total_quota) * 100

    @property
    def quota_remaining(self):
        """Return remaining quota in bytes."""
        return max(0, self.total_quota - self.used_quota)

    def can_upload_file(self, file_size):
        """Check if user can upload a file of given size."""
        return (
            self.used_quota + file_size <= self.total_quota and
            self.file_count < self.max_files
        )

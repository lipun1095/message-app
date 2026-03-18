from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Contact, UserBlock

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model. Returns user profile information."""
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'avatar', 'bio', 'phone_number', 'date_of_birth',
            'is_online', 'last_seen', 'show_last_seen', 'show_online_status',
            'created_at'
        ]
        read_only_fields = ['id', 'is_online', 'last_seen', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration. Creates a new user account."""
    
    password = serializers.CharField(write_only=True, min_length=8, 
                                   help_text="Minimum 8 characters")
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone_number'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile updates. Allows users to update their profile information."""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'bio', 'phone_number',
            'date_of_birth', 'avatar', 'show_last_seen', 'show_online_status',
            'allow_messages_from', 'preferences'
        ]


class ContactSerializer(serializers.ModelSerializer):
    """Serializer for user contacts. Manages user's contact list."""
    
    contact_details = UserSerializer(source='contact', read_only=True)
    
    class Meta:
        model = Contact
        fields = ['id', 'contact', 'contact_details', 'nickname', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserBlockSerializer(serializers.ModelSerializer):
    """Serializer for blocked users. Manages users that have been blocked."""
    
    blocked_details = UserSerializer(source='blocked', read_only=True)
    
    class Meta:
        model = UserBlock
        fields = ['id', 'blocked', 'blocked_details', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserSearchSerializer(serializers.ModelSerializer):
    """Serializer for user search results. Returns minimal user information for search."""
    
    is_contact = serializers.SerializerMethodField(
        help_text="Whether this user is in your contacts"
    )
    is_blocked = serializers.SerializerMethodField(
        help_text="Whether you have blocked this user"
    )
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'avatar',
            'is_online', 'is_contact', 'is_blocked'
        ]
    
    def get_is_contact(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Contact.objects.filter(
                user=request.user, 
                contact=obj
            ).exists()
        return False
    
    def get_is_blocked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserBlock.objects.filter(
                blocker=request.user,
                blocked=obj
            ).exists()
        return False

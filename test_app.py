#!/usr/bin/env python
"""
Test script for the messaging application.
Run this script to test basic functionality.
"""

import os
import sys
import django
import requests
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'messaging_app.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Contact, UserBlock
from chat.models import Conversation, Message, ConversationParticipant

User = get_user_model()

def create_test_users():
    """Create test users for testing."""
    print("Creating test users...")
    
    users_data = [
        {'username': 'alice', 'email': 'alice@example.com', 'password': 'alice123'},
        {'username': 'bob', 'email': 'bob@example.com', 'password': 'bob123'},
        {'username': 'charlie', 'email': 'charlie@example.com', 'password': 'charlie123'},
    ]
    
    users = []
    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults={
                'email': user_data['email'],
                'first_name': user_data['username'].title(),
            }
        )
        if created:
            user.set_password(user_data['password'])
            user.save()
            print(f"Created user: {user.username}")
        else:
            print(f"User already exists: {user.username}")
        users.append(user)
    
    return users

def create_test_conversations(users):
    """Create test conversations."""
    print("\nCreating test conversations...")
    
    # Direct message between Alice and Bob
    conversation1 = Conversation.objects.create(
        conversation_type='direct',
        creator=users[0]  # Alice
    )
    
    ConversationParticipant.objects.create(
        conversation=conversation1,
        user=users[0],  # Alice
        role='admin'
    )
    ConversationParticipant.objects.create(
        conversation=conversation1,
        user=users[1],  # Bob
        role='member'
    )
    
    # Group chat with all users
    conversation2 = Conversation.objects.create(
        name='Test Group Chat',
        conversation_type='group',
        creator=users[0],  # Alice
        description='A test group chat for all users'
    )
    
    for user in users:
        ConversationParticipant.objects.create(
            conversation=conversation2,
            user=user,
            role='admin' if user == users[0] else 'member'
        )
    
    print(f"Created direct conversation: {conversation1}")
    print(f"Created group conversation: {conversation2}")
    
    return [conversation1, conversation2]

def create_test_messages(users, conversations):
    """Create test messages."""
    print("\nCreating test messages...")
    
    # Messages in direct conversation
    Message.objects.create(
        conversation=conversations[0],
        sender=users[0],  # Alice
        content="Hi Bob! How are you?",
        message_type='text',
        encrypted_key="test_key_1",
        iv="test_iv_1"
    )
    
    Message.objects.create(
        conversation=conversations[0],
        sender=users[1],  # Bob
        content="Hey Alice! I'm doing great, thanks!",
        message_type='text',
        encrypted_key="test_key_2",
        iv="test_iv_2"
    )
    
    # Messages in group conversation
    Message.objects.create(
        conversation=conversations[1],
        sender=users[0],  # Alice
        content="Welcome everyone to the group chat!",
        message_type='text',
        encrypted_key="test_key_3",
        iv="test_iv_3"
    )
    
    print("Created test messages")

def test_api_endpoints():
    """Test API endpoints."""
    print("\nTesting API endpoints...")
    
    base_url = "http://localhost:8000/api"
    
    # Test user registration
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123",
        "password_confirm": "test123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/register/", json=register_data)
        if response.status_code == 201:
            print("✓ User registration API works")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ User registration failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to API server. Make sure the server is running on localhost:8000")
        return
    
    # Test login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/login/", json=login_data)
        if response.status_code == 200:
            print("✓ Login API works")
            token_data = response.json()
            access_token = token_data.get('access')
            
            # Test authenticated endpoint
            headers = {'Authorization': f'Bearer {access_token}'}
            response = requests.get(f"{base_url}/auth/profile/", headers=headers)
            if response.status_code == 200:
                print("✓ Authenticated profile API works")
            else:
                print(f"✗ Profile API failed: {response.status_code}")
        else:
            print(f"✗ Login failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to API server")

def main():
    """Main test function."""
    print("=== Messaging Application Test ===\n")
    
    # Create test data
    users = create_test_users()
    conversations = create_test_conversations(users)
    create_test_messages(users, conversations)
    
    # Test APIs
    test_api_endpoints()
    
    print("\n=== Test Summary ===")
    print(f"Users created: {User.objects.count()}")
    print(f"Conversations created: {Conversation.objects.count()}")
    print(f"Messages created: {Message.objects.count()}")
    print(f"Participants created: {ConversationParticipant.objects.count()}")
    
    print("\n=== Setup Complete ===")
    print("To start the development server:")
    print("1. Activate virtual environment: source venv/bin/activate")
    print("2. Start server: python manage.py runserver")
    print("3. Visit admin panel: http://localhost:8000/admin/")
    print("4. API endpoints available at: http://localhost:8000/api/")

if __name__ == "__main__":
    main()

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from chat.models import Conversation, Message, ConversationParticipant, TypingIndicator
from cryptography.fernet import Fernet
import base64

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.conversation_group_name = f'chat_{self.conversation_id}'
        
        # Check if user is authenticated
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        
        # Check if user is participant in conversation
        is_participant = await self.is_conversation_participant()
        if not is_participant:
            await self.close()
            return
        
        # Join conversation group
        await self.channel_layer.group_add(
            self.conversation_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Update user online status
        await self.update_user_online_status(True)
    
    async def disconnect(self, close_code):
        # Leave conversation group
        await self.channel_layer.group_discard(
            self.conversation_group_name,
            self.channel_name
        )
        
        # Update user offline status
        await self.update_user_online_status(False)
    
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type', 'text')
        
        if message_type == 'text':
            await self.handle_text_message(text_data_json)
        elif message_type == 'file':
            await self.handle_file_message(text_data_json)
        elif message_type == 'typing':
            await self.handle_typing_indicator(text_data_json)
    
    async def handle_text_message(self, data):
        content = data['content']
        reply_to_id = data.get('reply_to', None)
        
        # Save message to database
        message = await self.save_message(content, 'text', reply_to_id)
        
        # Send message to conversation group
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': message.id,
                    'content': content,  # Will be encrypted
                    'sender': {
                        'id': self.scope["user"].id,
                        'username': self.scope["user"].username,
                        'avatar': self.scope["user"].avatar.url if self.scope["user"].avatar else None
                    },
                    'timestamp': message.timestamp.isoformat(),
                    'message_type': 'text',
                    'reply_to': reply_to_id
                }
            }
        )
    
    async def handle_file_message(self, data):
        file_id = data['file_id']
        reply_to_id = data.get('reply_to', None)
        
        # Save file message to database
        message = await self.save_message(file_id, 'file', reply_to_id)
        
        # Send file message to conversation group
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': message.id,
                    'file_id': file_id,
                    'sender': {
                        'id': self.scope["user"].id,
                        'username': self.scope["user"].username,
                        'avatar': self.scope["user"].avatar.url if self.scope["user"].avatar else None
                    },
                    'timestamp': message.timestamp.isoformat(),
                    'message_type': 'file',
                    'reply_to': reply_to_id
                }
            }
        )
    
    async def handle_typing_indicator(self, data):
        is_typing = data.get('is_typing', False)
        
        # Update typing indicator
        await self.update_typing_indicator(is_typing)
        
        # Send typing indicator to conversation group
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'typing_indicator',
                'user': {
                    'id': self.scope["user"].id,
                    'username': self.scope["user"].username
                },
                'is_typing': is_typing
            }
        )
    
    async def chat_message(self, event):
        message = event['message']
        
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': message
        }))
    
    async def typing_indicator(self, event):
        # Don't send typing indicator back to sender
        if event['user']['id'] != self.scope["user"].id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'user': event['user'],
                'is_typing': event['is_typing']
            }))
    
    @database_sync_to_async
    def is_conversation_participant(self):
        try:
            participant = ConversationParticipant.objects.get(
                conversation_id=self.conversation_id,
                user=self.scope["user"],
                is_active=True
            )
            return True
        except ConversationParticipant.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, content, message_type, reply_to_id):
        conversation = Conversation.objects.get(id=self.conversation_id)
        
        # Generate symmetric key for this message
        symmetric_key = Fernet.generate_key()
        
        # Encrypt content
        f = Fernet(symmetric_key)
        encrypted_content = f.encrypt(content.encode())
        
        message = Message.objects.create(
            conversation=conversation,
            sender=self.scope["user"],
            content=encrypted_content.decode(),
            message_type=message_type,
            encrypted_key=base64.b64encode(symmetric_key).decode(),
            iv=base64.urlsafe_b64encode(b'initialization_vector').decode()[:32],
            reply_to_id=reply_to_id
        )
        
        # Update conversation timestamp
        conversation.updated_at = message.timestamp
        conversation.save()
        
        return message
    
    @database_sync_to_async
    def update_user_online_status(self, is_online):
        user = self.scope["user"]
        user.is_online = is_online
        user.save()
    
    @database_sync_to_async
    def update_typing_indicator(self, is_typing):
        conversation = Conversation.objects.get(id=self.conversation_id)
        
        typing_indicator, created = TypingIndicator.objects.update_or_create(
            conversation=conversation,
            user=self.scope["user"],
            defaults={'is_typing': is_typing}
        )
        
        if not created and not is_typing:
            typing_indicator.delete()


class TypingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.typing_group_name = f'typing_{self.conversation_id}'
        
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.typing_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.typing_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        is_typing = data.get('is_typing', False)
        
        # Broadcast typing indicator
        await self.channel_layer.group_send(
            self.typing_group_name,
            {
                'type': 'typing_broadcast',
                'user': {
                    'id': self.scope["user"].id,
                    'username': self.scope["user"].username
                },
                'is_typing': is_typing
            }
        )
    
    async def typing_broadcast(self, event):
        if event['user']['id'] != self.scope["user"].id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'user': event['user'],
                'is_typing': event['is_typing']
            }))


class PresenceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        
        self.presence_group_name = 'presence'
        
        await self.channel_layer.group_add(
            self.presence_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Announce user online
        await self.channel_layer.group_send(
            self.presence_group_name,
            {
                'type': 'presence_update',
                'user': {
                    'id': self.scope["user"].id,
                    'username': self.scope["user"].username
                },
                'status': 'online'
            }
        )
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.presence_group_name,
            self.channel_name
        )
        
        # Announce user offline
        await self.channel_layer.group_send(
            self.presence_group_name,
            {
                'type': 'presence_update',
                'user': {
                    'id': self.scope["user"].id,
                    'username': self.scope["user"].username
                },
                'status': 'offline'
            }
        )
    
    async def presence_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'presence',
            'user': event['user'],
            'status': event['status']
        }))

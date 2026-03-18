from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from .models import Conversation, Message, ConversationParticipant, MessageReaction, TypingIndicator
from .serializers import (
    ConversationSerializer, ConversationCreateSerializer, MessageSerializer,
    MessageCreateSerializer, MessageReactionSerializer, TypingIndicatorSerializer
)

User = get_user_model()


class ConversationListView(generics.ListCreateAPIView):
    """List and create conversations."""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ConversationCreateSerializer
        return ConversationSerializer
    
    def get_queryset(self):
        return Conversation.objects.filter(
            participants__user=self.request.user,
            participants__is_active=True
        ).select_related('creator').prefetch_related('participants__user')
    
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)


class ConversationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Conversation detail view."""
    
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Conversation.objects.filter(
            participants__user=self.request.user,
            participants__is_active=True
        ).select_related('creator').prefetch_related('participants__user')


class MessageListView(generics.ListAPIView):
    """List messages in a conversation."""
    
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']
        
        # Check if user is participant
        if not ConversationParticipant.objects.filter(
            conversation_id=conversation_id,
            user=self.request.user,
            is_active=True
        ).exists():
            return Message.objects.none()
        
        return Message.objects.filter(
            conversation_id=conversation_id,
            is_deleted=False
        ).select_related('sender', 'reply_to').prefetch_related('reactions__user')


class MessageCreateView(generics.CreateAPIView):
    """Create a new message."""
    
    serializer_class = MessageCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        conversation_id = self.kwargs['conversation_id']
        conversation = get_object_or_404(Conversation, id=conversation_id)
        
        # Check if user is participant
        participant = ConversationParticipant.objects.filter(
            conversation=conversation,
            user=self.request.user,
            is_active=True
        ).first()
        
        if not participant:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You are not a participant in this conversation")
        
        serializer.save(
            conversation=conversation,
            sender=self.request.user
        )
        
        # Update conversation timestamp
        conversation.save()


class MessageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Message detail view."""
    
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Message.objects.filter(
            sender=self.request.user,
            is_deleted=False
        ).select_related('conversation', 'reply_to')
    
    def perform_destroy(self, instance):
        # Soft delete
        instance.is_deleted = True
        instance.save()


class MessageReactionView(generics.ListCreateAPIView):
    """List and create message reactions."""
    
    serializer_class = MessageReactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        message_id = self.kwargs['message_id']
        return MessageReaction.objects.filter(message_id=message_id)
    
    def perform_create(self, serializer):
        message_id = self.kwargs['message_id']
        message = get_object_or_404(Message, id=message_id)
        
        # Check if user can access this message
        if not ConversationParticipant.objects.filter(
            conversation=message.conversation,
            user=self.request.user,
            is_active=True
        ).exists():
            raise PermissionError("You cannot access this message")
        
        serializer.save(
            message=message,
            user=self.request.user
        )


class MessageReactionDeleteView(generics.DestroyAPIView):
    """Delete a message reaction."""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        message_id = self.kwargs['message_id']
        reaction_id = self.kwargs['reaction_id']
        
        try:
            return MessageReaction.objects.get(
                id=reaction_id,
                message_id=message_id,
                user=self.request.user
            )
        except MessageReaction.DoesNotExist:
            raise status.HTTP_404_NOT_FOUND


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_messages_as_read(request, conversation_id):
    """Mark messages as read for a conversation."""
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is participant
        participant = ConversationParticipant.objects.filter(
            conversation=conversation,
            user=request.user,
            is_active=True
        ).first()
        
        if not participant:
            return Response(
                {'error': 'You are not a participant in this conversation'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get the latest message
        latest_message = Message.objects.filter(
            conversation=conversation,
            is_deleted=False
        ).order_by('-timestamp').first()
        
        if latest_message:
            participant.last_read_message = latest_message
            participant.save()
        
        return Response({'message': 'Messages marked as read'})
    
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_participant(request, conversation_id):
    """Add a participant to a conversation."""
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is admin or creator
        participant = ConversationParticipant.objects.filter(
            conversation=conversation,
            user=request.user,
            is_active=True,
            role__in=['admin', 'creator']
        ).first()
        
        if not participant:
            return Response(
                {'error': 'Only admins can add participants'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        user_id = request.data.get('user_id')
        
        try:
            user_to_add = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if user is already a participant
        if ConversationParticipant.objects.filter(
            conversation=conversation,
            user=user_to_add
        ).exists():
            return Response(
                {'error': 'User is already a participant'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check max participants limit
        current_participants = ConversationParticipant.objects.filter(
            conversation=conversation,
            is_active=True
        ).count()
        
        if current_participants >= conversation.max_participants:
            return Response(
                {'error': 'Conversation has reached maximum participants'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Add participant
        ConversationParticipant.objects.create(
            conversation=conversation,
            user=user_to_add,
            role='member'
        )
        
        return Response({'message': 'Participant added successfully'})
    
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def remove_participant(request, conversation_id, user_id):
    """Remove a participant from a conversation."""
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is admin/creator or removing themselves
        participant = ConversationParticipant.objects.filter(
            conversation=conversation,
            user=request.user,
            is_active=True,
            role__in=['admin', 'creator']
        ).first()
        
        is_self_removal = str(request.user.id) == str(user_id)
        
        if not participant and not is_self_removal:
            return Response(
                {'error': 'Only admins can remove participants'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            participant_to_remove = ConversationParticipant.objects.get(
                conversation=conversation,
                user_id=user_id,
                is_active=True
            )
        except ConversationParticipant.DoesNotExist:
            return Response(
                {'error': 'Participant not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Cannot remove creator
        if participant_to_remove.user == conversation.creator:
            return Response(
                {'error': 'Cannot remove conversation creator'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        participant_to_remove.is_active = False
        participant_to_remove.save()
        
        return Response({'message': 'Participant removed successfully'})
    
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )

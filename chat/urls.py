from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    # Conversations
    path('', views.ConversationListView.as_view(), name='conversation_list'),
    path('<int:pk>/', views.ConversationDetailView.as_view(), name='conversation_detail'),
    
    # Messages
    path('<int:conversation_id>/messages/', views.MessageListView.as_view(), name='message_list'),
    path('<int:conversation_id>/messages/create/', views.MessageCreateView.as_view(), name='message_create'),
    path('messages/<int:pk>/', views.MessageDetailView.as_view(), name='message_detail'),
    
    # Message Reactions
    path('messages/<int:message_id>/reactions/', views.MessageReactionView.as_view(), name='message_reactions'),
    path('messages/<int:message_id>/reactions/<int:reaction_id>/', views.MessageReactionDeleteView.as_view(), name='message_reaction_delete'),
    
    # Conversation Management
    path('<int:conversation_id>/read/', views.mark_messages_as_read, name='mark_read'),
    path('<int:conversation_id>/add-participant/', views.add_participant, name='add_participant'),
    path('<int:conversation_id>/remove-participant/<int:user_id>/', views.remove_participant, name='remove_participant'),
]

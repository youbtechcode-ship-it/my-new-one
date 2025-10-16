"""
URL configuration for messaging app
"""

from django.urls import path
from .views import (
    ChatListView, ChatDetailView, MessageListView, start_chat,
    mark_messages_read, set_typing, get_typing_indicators,
    delete_chat, chat_stats
)

urlpatterns = [
    # Chats
    path('chats/', ChatListView.as_view(), name='chat-list'),
    path('chats/<int:pk>/', ChatDetailView.as_view(), name='chat-detail'),
    path('chats/<int:chat_id>/messages/', MessageListView.as_view(), name='message-list'),
    path('chats/<int:chat_id>/delete/', delete_chat, name='delete-chat'),
    
    # Chat management
    path('start-chat/<int:user_id>/', start_chat, name='start-chat'),
    path('chats/<int:chat_id>/mark-read/', mark_messages_read, name='mark-messages-read'),
    
    # Typing indicators
    path('chats/<int:chat_id>/typing/', set_typing, name='set-typing'),
    path('chats/<int:chat_id>/typing-indicators/', get_typing_indicators, name='get-typing-indicators'),
    
    # Stats
    path('stats/', chat_stats, name='chat-stats'),
]
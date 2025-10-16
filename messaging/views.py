"""
Views for messaging app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Chat, Message, TypingIndicator
from .serializers import (
    ChatSerializer, MessageSerializer, MessageCreateSerializer, TypingIndicatorSerializer
)

User = get_user_model()


class ChatListView(generics.ListAPIView):
    """List user's chats"""
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Chat.objects.filter(
            participants=self.request.user,
            is_active=True
        ).prefetch_related('participants', 'messages').order_by('-updated_at')


class ChatDetailView(generics.RetrieveAPIView):
    """Get specific chat details"""
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Chat.objects.filter(
            participants=self.request.user,
            is_active=True
        ).prefetch_related('participants', 'messages')


class MessageListView(generics.ListCreateAPIView):
    """List and create messages for a chat"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MessageCreateSerializer
        return MessageSerializer
    
    def get_queryset(self):
        chat_id = self.kwargs['chat_id']
        return Message.objects.filter(
            chat_id=chat_id
        ).select_related('sender', 'sender__profile').order_by('-created_at')
    
    def perform_create(self, serializer):
        chat_id = self.kwargs['chat_id']
        try:
            chat = Chat.objects.get(id=chat_id, participants=self.request.user)
            serializer.save(chat=chat, sender=self.request.user)
        except Chat.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Chat not found")


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_chat(request, user_id):
    """Start a chat with another user"""
    try:
        target_user = User.objects.get(id=user_id)
        
        # Check if user can send messages
        if not request.user.can_send_message():
            return Response(
                {'error': 'You have reached your daily message limit'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if chat already exists
        chat = Chat.objects.filter(
            participants=request.user
        ).filter(
            participants=target_user
        ).first()
        
        if not chat:
            # Create new chat
            chat = Chat.objects.create()
            chat.participants.add(request.user, target_user)
        
        serializer = ChatSerializer(chat, context={'request': request})
        return Response(serializer.data)
    
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_messages_read(request, chat_id):
    """Mark messages in a chat as read"""
    try:
        chat = Chat.objects.get(id=chat_id, participants=request.user)
        message_ids = request.data.get('message_ids', [])
        
        if message_ids:
            messages = Message.objects.filter(
                id__in=message_ids,
                chat=chat
            ).exclude(sender=request.user)
            
            for message in messages:
                message.mark_as_read()
        
        return Response({'message': 'Messages marked as read'})
    
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Chat not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_typing(request, chat_id):
    """Set typing indicator for a chat"""
    try:
        chat = Chat.objects.get(id=chat_id, participants=request.user)
        is_typing = request.data.get('is_typing', False)
        
        typing_indicator, created = TypingIndicator.objects.get_or_create(
            chat=chat,
            user=request.user,
            defaults={'is_typing': is_typing}
        )
        
        if not created:
            typing_indicator.is_typing = is_typing
            typing_indicator.save()
        
        return Response({'message': 'Typing indicator updated'})
    
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Chat not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_typing_indicators(request, chat_id):
    """Get typing indicators for a chat"""
    try:
        chat = Chat.objects.get(id=chat_id, participants=request.user)
        indicators = TypingIndicator.objects.filter(
            chat=chat,
            is_typing=True
        ).exclude(user=request.user).select_related('user')
        
        serializer = TypingIndicatorSerializer(indicators, many=True)
        return Response({'indicators': serializer.data})
    
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Chat not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_chat(request, chat_id):
    """Delete a chat"""
    try:
        chat = Chat.objects.get(id=chat_id, participants=request.user)
        chat.is_active = False
        chat.save()
        
        return Response({'message': 'Chat deleted successfully'})
    
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Chat not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def chat_stats(request):
    """Get messaging statistics for user"""
    user = request.user
    
    # Get total chats
    total_chats = Chat.objects.filter(participants=user, is_active=True).count()
    
    # Get total messages sent today
    from django.utils import timezone
    today = timezone.now().date()
    messages_today = Message.objects.filter(
        sender=user,
        created_at__date=today
    ).count()
    
    # Get unread messages count
    unread_count = 0
    for chat in Chat.objects.filter(participants=user, is_active=True):
        unread_count += chat.get_unread_count(user)
    
    return Response({
        'total_chats': total_chats,
        'messages_today': messages_today,
        'unread_messages': unread_count,
        'daily_limit': 50,
        'remaining_messages': 50 - messages_today
    })
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer

User = get_user_model()


class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Conversation.objects.filter(
            participants=self.request.user
        ).prefetch_related('participants', 'messages')


class ConversationDetailView(generics.RetrieveAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Conversation.objects.filter(participants=self.request.user)


class CreateConversationView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        username = request.data.get('username')
        
        try:
            other_user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if other_user == request.user:
            return Response({'error': 'Cannot create conversation with yourself'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Find existing conversation
        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=other_user
        ).first()
        
        if not conversation:
            # Create new conversation
            conversation = Conversation.objects.create()
            conversation.participants.add(request.user, other_user)
        
        serializer = ConversationSerializer(conversation, context={'request': request})
        return Response(serializer.data)


class ConversationMessagesView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        conversation_id = self.kwargs.get('conversation_id')
        
        # Ensure user is participant in conversation
        conversation = Conversation.objects.filter(
            id=conversation_id,
            participants=self.request.user
        ).first()
        
        if not conversation:
            return Message.objects.none()
        
        return Message.objects.filter(conversation=conversation).select_related('sender')
    
    def perform_create(self, serializer):
        conversation_id = self.kwargs.get('conversation_id')
        
        try:
            conversation = Conversation.objects.get(
                id=conversation_id,
                participants=self.request.user
            )
        except Conversation.DoesNotExist:
            raise serializers.ValidationError("Conversation not found")
        
        try:
            serializer.save(conversation=conversation)
        except ValueError as e:
            raise serializers.ValidationError(str(e))


class MarkMessageAsReadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, message_id):
        try:
            message = Message.objects.get(
                id=message_id,
                conversation__participants=request.user
            )
            message.mark_as_read(request.user)
            return Response({'message': 'Message marked as read'})
        except Message.DoesNotExist:
            return Response({'error': 'Message not found'}, status=status.HTTP_404_NOT_FOUND)
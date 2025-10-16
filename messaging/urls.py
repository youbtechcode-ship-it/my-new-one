from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    # Conversations
    path('conversations/', views.ConversationListView.as_view(), name='conversation_list'),
    path('conversations/create/', views.CreateConversationView.as_view(), name='create_conversation'),
    path('conversations/<int:pk>/', views.ConversationDetailView.as_view(), name='conversation_detail'),
    
    # Messages
    path('conversations/<int:conversation_id>/messages/', views.ConversationMessagesView.as_view(), name='conversation_messages'),
    path('messages/<int:message_id>/read/', views.MarkMessageAsReadView.as_view(), name='mark_message_read'),
]
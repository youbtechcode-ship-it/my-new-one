import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { messageAPI } from '../../utils/api';
import { useWebSocket } from '../../context/WebSocketContext';
import { useAuth } from '../../context/AuthContext';

function Messages() {
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const { user } = useAuth();
  const { connect, disconnect, send } = useWebSocket();

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    if (user) {
      const ws = connect(`chat/${user.id}`, (data) => {
        if (data.type === 'new_message') {
          setMessages(prev => [...prev, data.message]);
        }
      });

      return () => {
        disconnect(`chat/${user.id}`);
      };
    }
  }, [user]);

  const loadConversations = async () => {
    try {
      const response = await messageAPI.getConversations();
      setConversations(response.data);
    } catch (error) {
      console.error('Failed to load conversations:', error);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!newMessage.trim() || !activeConversation) return;

    try {
      const response = await messageAPI.send({
        receiver_id: activeConversation.partner.id,
        text: newMessage,
      });
      
      setMessages(prev => [...prev, response.data]);
      setNewMessage('');

      // Send via WebSocket for realtime
      send(`chat/${activeConversation.partner.id}`, {
        type: 'send_message',
        message: response.data,
      });
    } catch (error) {
      console.error('Failed to send message:', error);
    }
  };

  return (
    <div className="pb-20 lg:pb-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl overflow-hidden"
        style={{ height: 'calc(100vh - 200px)' }}
      >
        <div className="flex h-full">
          {/* Conversations List */}
          <div className="w-full lg:w-1/3 border-r border-gray-200 overflow-y-auto">
            <div className="p-4 border-b border-gray-200">
              <h2 className="text-xl font-bold text-black">Messages</h2>
            </div>
            
            <div>
              {conversations.length === 0 ? (
                <div className="p-6 text-center text-gray-500">
                  No conversations yet
                </div>
              ) : (
                conversations.map((conv) => (
                  <div
                    key={conv.partner.id}
                    onClick={() => setActiveConversation(conv)}
                    className={`p-4 border-b border-gray-100 cursor-pointer hover:bg-gray-50 ${
                      activeConversation?.partner.id === conv.partner.id ? 'bg-gray-100' : ''
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-12 h-12 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold">
                        {conv.partner.username[0].toUpperCase()}
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-black truncate">
                          {conv.partner.username}
                        </p>
                        <p className="text-sm text-gray-600 truncate">
                          {conv.last_message?.text}
                        </p>
                      </div>
                      {conv.unread_count > 0 && (
                        <div className="w-6 h-6 bg-youbgram-blue rounded-full flex items-center justify-center text-white text-xs font-bold">
                          {conv.unread_count}
                        </div>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Chat Area */}
          <div className="hidden lg:flex lg:w-2/3 flex-col">
            {activeConversation ? (
              <>
                {/* Chat Header */}
                <div className="p-4 border-b border-gray-200 flex items-center gap-3">
                  <div className="w-10 h-10 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold">
                    {activeConversation.partner.username[0].toUpperCase()}
                  </div>
                  <div>
                    <p className="font-medium text-black">
                      {activeConversation.partner.username}
                    </p>
                  </div>
                </div>

                {/* Messages */}
                <div className="flex-1 overflow-y-auto p-4 space-y-3">
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex ${
                        message.sender.id === user?.id ? 'justify-end' : 'justify-start'
                      }`}
                    >
                      <div
                        className={`max-w-xs px-4 py-2 rounded-2xl ${
                          message.sender.id === user?.id
                            ? 'bg-youbgram-blue text-white'
                            : 'bg-gray-100 text-black'
                        }`}
                      >
                        <p>{message.text}</p>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Message Input */}
                <form onSubmit={handleSendMessage} className="p-4 border-t border-gray-200">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={newMessage}
                      onChange={(e) => setNewMessage(e.target.value)}
                      placeholder="Type a message..."
                      className="flex-1 px-4 py-2 bg-gray-50 rounded-full focus:outline-none focus:ring-2 focus:ring-youbgram-blue text-black"
                      maxLength={500}
                    />
                    <motion.button
                      type="submit"
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                      className="px-6 py-2 bg-youbgram-blue text-white rounded-full font-medium"
                    >
                      Send
                    </motion.button>
                  </div>
                </form>
              </>
            ) : (
              <div className="flex-1 flex items-center justify-center text-gray-500">
                Select a conversation to start messaging
              </div>
            )}
          </div>
        </div>
      </motion.div>
    </div>
  );
}

export default Messages;

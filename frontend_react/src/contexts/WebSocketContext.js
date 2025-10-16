import React, { createContext, useContext, useEffect, useRef, useState } from 'react';
import { useAuth } from './AuthContext';
import toast from 'react-hot-toast';

const WebSocketContext = createContext();

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};

export const WebSocketProvider = ({ children }) => {
  const { user, isAuthenticated } = useAuth();
  const [connections, setConnections] = useState({});
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const connectionsRef = useRef({});

  // WebSocket connection management
  const connectWebSocket = (url, name) => {
    if (!isAuthenticated || !user) return null;

    const ws = new WebSocket(`ws://localhost:8000${url}`);
    
    ws.onopen = () => {
      console.log(`${name} WebSocket connected`);
      setConnections(prev => ({ ...prev, [name]: ws }));
      connectionsRef.current[name] = ws;
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(name, data);
      } catch (error) {
        console.error(`Error parsing ${name} WebSocket message:`, error);
      }
    };

    ws.onclose = () => {
      console.log(`${name} WebSocket disconnected`);
      setConnections(prev => {
        const newConnections = { ...prev };
        delete newConnections[name];
        return newConnections;
      });
      delete connectionsRef.current[name];
    };

    ws.onerror = (error) => {
      console.error(`${name} WebSocket error:`, error);
    };

    return ws;
  };

  const disconnectWebSocket = (name) => {
    if (connectionsRef.current[name]) {
      connectionsRef.current[name].close();
      delete connectionsRef.current[name];
    }
  };

  const sendMessage = (name, message) => {
    if (connectionsRef.current[name]) {
      connectionsRef.current[name].send(JSON.stringify(message));
    }
  };

  const handleWebSocketMessage = (name, data) => {
    switch (name) {
      case 'feed':
        handleFeedMessage(data);
        break;
      case 'notifications':
        handleNotificationMessage(data);
        break;
      case 'xp':
        handleXPMessage(data);
        break;
      case 'ads':
        handleAdMessage(data);
        break;
      default:
        console.log(`Unhandled ${name} message:`, data);
    }
  };

  const handleFeedMessage = (data) => {
    switch (data.type) {
      case 'new_post':
        toast.success('New post from your feed!');
        break;
      case 'like_update':
        // Handle like updates
        break;
      case 'comment_update':
        // Handle comment updates
        break;
      default:
        console.log('Unhandled feed message:', data);
    }
  };

  const handleNotificationMessage = (data) => {
    switch (data.type) {
      case 'new_notification':
        setNotifications(prev => [data.notification, ...prev]);
        setUnreadCount(prev => prev + 1);
        toast.success(data.notification.title);
        break;
      default:
        console.log('Unhandled notification message:', data);
    }
  };

  const handleXPMessage = (data) => {
    switch (data.type) {
      case 'xp_update':
        if (data.leveled_up) {
          toast.success(`Level Up! You're now level ${data.new_level}!`, {
            duration: 5000,
            style: {
              background: '#00BFFF',
              color: '#000000',
            },
          });
        } else {
          toast.success(`+${data.xp_gained} XP earned!`);
        }
        break;
      default:
        console.log('Unhandled XP message:', data);
    }
  };

  const handleAdMessage = (data) => {
    switch (data.type) {
      case 'ad_update':
        // Handle ad updates
        break;
      default:
        console.log('Unhandled ad message:', data);
    }
  };

  // Initialize WebSocket connections when user is authenticated
  useEffect(() => {
    if (isAuthenticated && user) {
      // Connect to feed updates
      connectWebSocket('/ws/feed/', 'feed');
      
      // Connect to notifications
      connectWebSocket('/ws/notify/', 'notifications');
      
      // Connect to XP updates
      connectWebSocket('/ws/xp/', 'xp');
      
      // Connect to ads
      connectWebSocket('/ws/ads/', 'ads');
    }

    // Cleanup on unmount or when user changes
    return () => {
      Object.keys(connectionsRef.current).forEach(name => {
        disconnectWebSocket(name);
      });
    };
  }, [isAuthenticated, user]);

  // Chat WebSocket connection
  const connectChat = (userId) => {
    const name = `chat_${userId}`;
    if (!connectionsRef.current[name]) {
      connectWebSocket(`/ws/chat/${userId}/`, name);
    }
    return connectionsRef.current[name];
  };

  const disconnectChat = (userId) => {
    const name = `chat_${userId}`;
    disconnectWebSocket(name);
  };

  const sendChatMessage = (userId, message) => {
    const name = `chat_${userId}`;
    sendMessage(name, {
      type: 'send_message',
      text: message,
      sender_id: user.id,
    });
  };

  const sendTypingIndicator = (userId, isTyping) => {
    const name = `chat_${userId}`;
    sendMessage(name, {
      type: isTyping ? 'typing' : 'stop_typing',
      user_id: user.id,
    });
  };

  const value = {
    connections,
    notifications,
    unreadCount,
    setUnreadCount,
    sendMessage,
    connectChat,
    disconnectChat,
    sendChatMessage,
    sendTypingIndicator,
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};
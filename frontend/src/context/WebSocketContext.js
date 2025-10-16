import React, { createContext, useContext, useEffect, useState, useRef } from 'react';
import { useAuth } from './AuthContext';

const WebSocketContext = createContext();

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within WebSocketProvider');
  }
  return context;
};

const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000';

export const WebSocketProvider = ({ children }) => {
  const { user } = useAuth();
  const [connections, setConnections] = useState({});
  const [messages, setMessages] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [xpUpdates, setXpUpdates] = useState([]);
  const [feedUpdates, setFeedUpdates] = useState([]);
  const connectionsRef = useRef({});

  const connect = (channel, onMessage) => {
    if (!user) return;

    const ws = new WebSocket(`${WS_URL}/ws/${channel}/`);

    ws.onopen = () => {
      console.log(`WebSocket connected: ${channel}`);
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (onMessage) {
        onMessage(data);
      }
      
      // Handle different message types
      switch (data.type) {
        case 'new_post':
          setFeedUpdates(prev => [...prev, data.post]);
          break;
        case 'new_message':
          setMessages(prev => [...prev, data.message]);
          break;
        case 'new_notification':
          setNotifications(prev => [...prev, data.notification]);
          break;
        case 'xp_update':
          setXpUpdates(prev => [...prev, data]);
          break;
        default:
          break;
      }
    };

    ws.onerror = (error) => {
      console.error(`WebSocket error on ${channel}:`, error);
    };

    ws.onclose = () => {
      console.log(`WebSocket closed: ${channel}`);
      // Attempt to reconnect after 3 seconds
      setTimeout(() => {
        if (user && connectionsRef.current[channel]) {
          connect(channel, onMessage);
        }
      }, 3000);
    };

    connectionsRef.current[channel] = ws;
    setConnections(prev => ({ ...prev, [channel]: ws }));

    return ws;
  };

  const disconnect = (channel) => {
    const ws = connectionsRef.current[channel];
    if (ws) {
      ws.close();
      delete connectionsRef.current[channel];
      setConnections(prev => {
        const newConnections = { ...prev };
        delete newConnections[channel];
        return newConnections;
      });
    }
  };

  const send = (channel, data) => {
    const ws = connectionsRef.current[channel];
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(data));
    }
  };

  useEffect(() => {
    // Cleanup on unmount
    return () => {
      Object.keys(connectionsRef.current).forEach(channel => {
        disconnect(channel);
      });
    };
  }, []);

  const value = {
    connect,
    disconnect,
    send,
    connections,
    messages,
    notifications,
    xpUpdates,
    feedUpdates,
    clearMessages: () => setMessages([]),
    clearNotifications: () => setNotifications([]),
    clearXpUpdates: () => setXpUpdates([]),
    clearFeedUpdates: () => setFeedUpdates([]),
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};

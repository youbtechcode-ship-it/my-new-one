import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { notificationAPI } from '../../utils/api';
import { useWebSocket } from '../../context/WebSocketContext';

function NotificationPanel({ onClose }) {
  const [notifications, setNotifications] = useState([]);
  const { connect, disconnect } = useWebSocket();

  useEffect(() => {
    loadNotifications();
    
    const ws = connect('notify', (data) => {
      if (data.type === 'new_notification') {
        setNotifications(prev => [data.notification, ...prev]);
      }
    });

    return () => {
      disconnect('notify');
    };
  }, []);

  const loadNotifications = async () => {
    try {
      const response = await notificationAPI.getAll();
      setNotifications(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to load notifications:', error);
    }
  };

  const handleMarkRead = async (id) => {
    try {
      await notificationAPI.markRead(id);
      setNotifications(prev => 
        prev.map(n => n.id === id ? { ...n, is_read: true } : n)
      );
    } catch (error) {
      console.error('Failed to mark as read:', error);
    }
  };

  const handleClearAll = async () => {
    try {
      await notificationAPI.clearAll();
      setNotifications([]);
    } catch (error) {
      console.error('Failed to clear notifications:', error);
    }
  };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
        onClick={onClose}
      >
        <motion.div
          initial={{ x: 300, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: 300, opacity: 0 }}
          onClick={(e) => e.stopPropagation()}
          className="bg-white rounded-2xl shadow-2xl w-full max-w-md h-[80vh] flex flex-col"
        >
          <div className="p-4 border-b border-gray-200 flex items-center justify-between">
            <h2 className="text-xl font-bold text-black">Notifications</h2>
            <div className="flex gap-2">
              <button
                onClick={handleClearAll}
                className="text-sm text-gray-600 hover:text-black"
              >
                Clear All
              </button>
              <button onClick={onClose} className="text-2xl text-gray-500">
                ×
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4">
            {notifications.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                No notifications yet
              </div>
            ) : (
              <div className="space-y-3">
                {notifications.map((notification) => (
                  <motion.div
                    key={notification.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`p-3 rounded-lg ${
                      notification.is_read ? 'bg-gray-50' : 'bg-blue-50'
                    }`}
                    onClick={() => !notification.is_read && handleMarkRead(notification.id)}
                  >
                    <div className="flex items-start gap-3">
                      <span className="text-2xl">
                        {notification.notification_type === 'like' && '❤️'}
                        {notification.notification_type === 'comment' && '💬'}
                        {notification.notification_type === 'follow' && '👤'}
                        {notification.notification_type === 'message' && '✉️'}
                        {notification.notification_type === 'xp' && '⭐'}
                        {notification.notification_type === 'level' && '🎉'}
                      </span>
                      <div className="flex-1">
                        <p className="text-sm text-black">{notification.message}</p>
                        <p className="text-xs text-gray-500 mt-1">
                          {new Date(notification.created_at).toLocaleString()}
                        </p>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            )}
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

export default NotificationPanel;

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useWebSocket } from '../../context/WebSocketContext';

function XPToast() {
  const [xpNotifications, setXpNotifications] = useState([]);
  const { connect, disconnect, xpUpdates } = useWebSocket();

  useEffect(() => {
    const ws = connect('xp', (data) => {
      if (data.type === 'xp_update') {
        const id = Date.now();
        setXpNotifications(prev => [...prev, { ...data, id }]);
        
        // Remove notification after 3 seconds
        setTimeout(() => {
          setXpNotifications(prev => prev.filter(n => n.id !== id));
        }, 3000);
      }
    });

    return () => {
      disconnect('xp');
    };
  }, []);

  useEffect(() => {
    xpUpdates.forEach(update => {
      const id = Date.now() + Math.random();
      setXpNotifications(prev => [...prev, { ...update, id }]);
      
      setTimeout(() => {
        setXpNotifications(prev => prev.filter(n => n.id !== id));
      }, 3000);
    });
  }, [xpUpdates]);

  return (
    <div className="fixed top-20 right-6 z-50 space-y-2">
      <AnimatePresence>
        {xpNotifications.map((notification) => (
          <motion.div
            key={notification.id}
            initial={{ opacity: 0, x: 100, scale: 0.8 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: 100, scale: 0.8 }}
            className="bg-youbgram-blue text-white px-6 py-3 rounded-full shadow-lg flex items-center gap-3"
          >
            <span className="text-2xl">⭐</span>
            <div>
              <p className="font-bold">+{notification.xp_gained} XP</p>
              <p className="text-xs opacity-90">Level {notification.level}</p>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}

export default XPToast;

import React from 'react';
import { motion } from 'framer-motion';

const NotificationDropdown = ({ onClose }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className="absolute right-0 top-full mt-2 w-80 bg-dark-800 border border-dark-700 rounded-lg shadow-lg z-50"
    >
      <div className="p-4">
        <h3 className="font-semibold text-white mb-3">Notifications</h3>
        <p className="text-dark-400 text-sm">No new notifications</p>
      </div>
    </motion.div>
  );
};

export default NotificationDropdown;
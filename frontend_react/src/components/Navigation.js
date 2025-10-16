import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, Bell, Settings, Menu, X } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useWebSocket } from '../contexts/WebSocketContext';
import SearchBar from './SearchBar';
import NotificationDropdown from './NotificationDropdown';
import UserDropdown from './UserDropdown';

const Navigation = ({ user, unreadCount, isMobile = false, onMenuClick }) => {
  const [showSearch, setShowSearch] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-dark-900/95 backdrop-blur-md border-b border-dark-700">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Left side */}
          <div className="flex items-center space-x-4">
            {isMobile && (
              <button
                onClick={onMenuClick}
                className="p-2 rounded-lg hover:bg-dark-800 transition-colors"
              >
                <Menu className="h-6 w-6 text-white" />
              </button>
            )}
            
            <h1 className="text-xl font-sf-pro font-semibold text-gradient">
              YouBGram
            </h1>
          </div>

          {/* Center - Search */}
          <div className="flex-1 max-w-lg mx-4">
            {showSearch ? (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="w-full"
              >
                <SearchBar onClose={() => setShowSearch(false)} />
              </motion.div>
            ) : (
              <button
                onClick={() => setShowSearch(true)}
                className="w-full flex items-center space-x-3 px-4 py-2 bg-dark-800 rounded-lg border border-dark-600 hover:border-dark-500 transition-colors"
              >
                <Search className="h-4 w-4 text-dark-400" />
                <span className="text-dark-400 text-sm">Search...</span>
              </button>
            )}
          </div>

          {/* Right side */}
          <div className="flex items-center space-x-2">
            {/* Notifications */}
            <div className="relative">
              <button
                onClick={() => setShowNotifications(!showNotifications)}
                className="p-2 rounded-lg hover:bg-dark-800 transition-colors relative"
              >
                <Bell className="h-6 w-6 text-white" />
                {unreadCount > 0 && (
                  <motion.span
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="absolute -top-1 -right-1 bg-primary-500 text-black text-xs font-bold rounded-full h-5 w-5 flex items-center justify-center"
                  >
                    {unreadCount > 99 ? '99+' : unreadCount}
                  </motion.span>
                )}
              </button>
              
              {showNotifications && (
                <NotificationDropdown onClose={() => setShowNotifications(false)} />
              )}
            </div>

            {/* Settings */}
            <button className="p-2 rounded-lg hover:bg-dark-800 transition-colors">
              <Settings className="h-6 w-6 text-white" />
            </button>

            {/* User Menu */}
            <div className="relative">
              <button
                onClick={() => setShowUserMenu(!showUserMenu)}
                className="flex items-center space-x-2 p-2 rounded-lg hover:bg-dark-800 transition-colors"
              >
                <img
                  src={user?.profile?.avatar || '/default-avatar.png'}
                  alt={user?.username}
                  className="h-8 w-8 rounded-full object-cover"
                />
              </button>
              
              {showUserMenu && (
                <UserDropdown onClose={() => setShowUserMenu(false)} />
              )}
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;
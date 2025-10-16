import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { useWebSocket } from '../contexts/WebSocketContext';
import { useTheme } from '../contexts/ThemeContext';
import Navigation from './Navigation';
import Sidebar from './Sidebar';
import MobileNavigation from './MobileNavigation';

const Layout = ({ children }) => {
  const { user } = useAuth();
  const { unreadCount } = useWebSocket();
  const { theme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const themeClasses = {
    dark: 'bg-black text-white',
    light: 'bg-white text-gray-900',
    amoled: 'bg-black text-white',
  };

  return (
    <div className={`min-h-screen ${themeClasses[theme]}`}>
      {/* Desktop Layout */}
      <div className="hidden lg:flex">
        {/* Sidebar */}
        <Sidebar 
          user={user} 
          unreadCount={unreadCount}
          isOpen={sidebarOpen}
          onToggle={() => setSidebarOpen(!sidebarOpen)}
        />
        
        {/* Main Content */}
        <div className="flex-1 flex flex-col">
          {/* Top Navigation */}
          <Navigation 
            user={user} 
            unreadCount={unreadCount}
            onMenuClick={() => setSidebarOpen(!sidebarOpen)}
          />
          
          {/* Page Content */}
          <main className="flex-1 overflow-y-auto">
            <AnimatePresence mode="wait">
              <motion.div
                key={window.location.pathname}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
                className="h-full"
              >
                {children}
              </motion.div>
            </AnimatePresence>
          </main>
        </div>
      </div>

      {/* Mobile Layout */}
      <div className="lg:hidden flex flex-col h-screen">
        {/* Top Navigation */}
        <Navigation 
          user={user} 
          unreadCount={unreadCount}
          isMobile={true}
        />
        
        {/* Page Content */}
        <main className="flex-1 overflow-y-auto pb-16">
          <AnimatePresence mode="wait">
            <motion.div
              key={window.location.pathname}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
              className="h-full"
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>
        
        {/* Bottom Navigation */}
        <MobileNavigation user={user} unreadCount={unreadCount} />
      </div>
    </div>
  );
};

export default Layout;
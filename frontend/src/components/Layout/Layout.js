import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../../context/AuthContext';
import NotificationPanel from '../Common/NotificationPanel';
import XPToast from '../Common/XPToast';

function Layout({ children }) {
  const location = useLocation();
  const { user } = useAuth();
  const [showNotifications, setShowNotifications] = useState(false);

  const navItems = [
    { path: '/', label: 'Home', icon: '🏠' },
    { path: '/explore', label: 'Explore', icon: '🔍' },
    { path: '/messages', label: 'Messages', icon: '💬' },
    { path: '/profile', label: 'Profile', icon: '👤' },
    { path: '/settings', label: 'Settings', icon: '⚙️' },
  ];

  return (
    <div className="min-h-screen bg-black">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block fixed left-0 top-0 h-full w-64 bg-youbgram-white border-r border-gray-200 p-6">
        <Link to="/" className="block mb-10">
          <h1 className="text-3xl font-bold text-black font-sf">YouBGram</h1>
        </Link>

        <nav className="space-y-2">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-4 px-4 py-3 rounded-xl transition-colors ${
                location.pathname === item.path
                  ? 'bg-youbgram-blue text-white'
                  : 'text-gray-700 hover:bg-gray-100'
              }`}
            >
              <span className="text-2xl">{item.icon}</span>
              <span className="font-medium">{item.label}</span>
            </Link>
          ))}
        </nav>

        {user && (
          <div className="absolute bottom-6 left-6 right-6">
            <div className="bg-gray-100 rounded-xl p-4">
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold">
                  {user.username?.[0]?.toUpperCase()}
                </div>
                <div>
                  <p className="font-medium text-black">{user.username}</p>
                  <p className="text-sm text-gray-500">Level {user.level}</p>
                </div>
              </div>
              <div className="mt-2">
                <div className="flex justify-between text-xs text-gray-600 mb-1">
                  <span>XP</span>
                  <span>{user.xp}</span>
                </div>
                <div className="w-full bg-gray-300 rounded-full h-2">
                  <div
                    className="bg-youbgram-blue h-2 rounded-full transition-all"
                    style={{ width: `${(user.xp % 50) * 2}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>
        )}
      </aside>

      {/* Main Content */}
      <main className="lg:ml-64 min-h-screen">
        <div className="max-w-4xl mx-auto p-4 lg:p-6">
          {/* Top Bar Mobile */}
          <div className="lg:hidden flex items-center justify-between mb-6 bg-white rounded-xl p-4">
            <h1 className="text-2xl font-bold text-black font-sf">YouBGram</h1>
            <button
              onClick={() => setShowNotifications(!showNotifications)}
              className="relative p-2"
            >
              <span className="text-2xl">🔔</span>
            </button>
          </div>

          {children}
        </div>
      </main>

      {/* Bottom Navigation Mobile */}
      <nav className="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-2">
        <div className="flex items-center justify-around">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex flex-col items-center gap-1 px-3 py-2 rounded-lg ${
                location.pathname === item.path
                  ? 'text-youbgram-blue'
                  : 'text-gray-500'
              }`}
            >
              <span className="text-xl">{item.icon}</span>
              <span className="text-xs font-medium">{item.label}</span>
            </Link>
          ))}
        </div>
      </nav>

      {/* Notification Panel */}
      {showNotifications && (
        <NotificationPanel onClose={() => setShowNotifications(false)} />
      )}

      {/* XP Toast Notifications */}
      <XPToast />
    </div>
  );
}

export default Layout;

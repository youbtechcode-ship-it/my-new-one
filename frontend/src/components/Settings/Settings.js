import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../../context/AuthContext';
import { settingsAPI } from '../../utils/api';
import { useNavigate } from 'react-router-dom';

function Settings() {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [settings, setSettings] = useState({
    theme: 'dark',
    accent_color: '#00BFFF',
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const response = await settingsAPI.get();
      setSettings(response.data);
    } catch (error) {
      console.error('Failed to load settings:', error);
    }
  };

  const handleSaveSettings = async () => {
    setLoading(true);
    try {
      await settingsAPI.update(settings);
      alert('Settings saved successfully!');
    } catch (error) {
      console.error('Failed to save settings:', error);
      alert('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="pb-20 lg:pb-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl p-6"
      >
        <h1 className="text-2xl font-bold text-black mb-6 font-sf">Settings</h1>

        {/* Theme Settings */}
        <div className="mb-6 pb-6 border-b border-gray-200">
          <h3 className="font-bold text-black mb-3">Theme</h3>
          <div className="space-y-2">
            {['dark', 'light', 'amoled'].map((theme) => (
              <label key={theme} className="flex items-center gap-3 cursor-pointer">
                <input
                  type="radio"
                  name="theme"
                  value={theme}
                  checked={settings.theme === theme}
                  onChange={(e) => setSettings({ ...settings, theme: e.target.value })}
                  className="w-4 h-4 text-youbgram-blue"
                />
                <span className="text-black capitalize">{theme}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Accent Color */}
        <div className="mb-6 pb-6 border-b border-gray-200">
          <h3 className="font-bold text-black mb-3">Accent Color</h3>
          <div className="flex items-center gap-3">
            <input
              type="color"
              value={settings.accent_color}
              onChange={(e) => setSettings({ ...settings, accent_color: e.target.value })}
              className="w-16 h-16 rounded-lg cursor-pointer"
            />
            <div>
              <p className="text-sm text-gray-600">Current color</p>
              <p className="text-black font-mono">{settings.accent_color}</p>
            </div>
          </div>
        </div>

        {/* Account Actions */}
        <div className="space-y-3">
          <motion.button
            onClick={handleSaveSettings}
            disabled={loading}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="w-full px-6 py-3 bg-youbgram-blue text-white rounded-lg font-medium disabled:opacity-50"
          >
            {loading ? 'Saving...' : 'Save Settings'}
          </motion.button>

          <motion.button
            onClick={handleLogout}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="w-full px-6 py-3 bg-gray-100 text-black rounded-lg font-medium hover:bg-gray-200"
          >
            Logout
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="w-full px-6 py-3 bg-red-50 text-red-600 rounded-lg font-medium hover:bg-red-100"
          >
            Delete Account
          </motion.button>
        </div>

        {/* App Info */}
        <div className="mt-8 pt-6 border-t border-gray-200 text-center">
          <p className="text-sm text-gray-500">YouBGram v1.0.0</p>
          <p className="text-xs text-gray-400 mt-1">
            Premium social experience
          </p>
        </div>
      </motion.div>
    </div>
  );
}

export default Settings;

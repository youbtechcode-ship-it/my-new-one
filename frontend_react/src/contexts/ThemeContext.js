import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

export const ThemeProvider = ({ children }) => {
  const [theme, setTheme] = useState(() => {
    const savedTheme = localStorage.getItem('theme');
    return savedTheme || 'dark';
  });

  const [accentColor, setAccentColor] = useState(() => {
    const savedColor = localStorage.getItem('accentColor');
    return savedColor || '#00BFFF';
  });

  useEffect(() => {
    localStorage.setItem('theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
    
    // Apply theme-specific styles
    if (theme === 'dark') {
      document.body.style.backgroundColor = '#000000';
      document.body.style.color = '#ffffff';
    } else if (theme === 'light') {
      document.body.style.backgroundColor = '#ffffff';
      document.body.style.color = '#000000';
    } else if (theme === 'amoled') {
      document.body.style.backgroundColor = '#000000';
      document.body.style.color = '#ffffff';
    }
  }, [theme]);

  useEffect(() => {
    localStorage.setItem('accentColor', accentColor);
    
    // Update CSS custom properties
    document.documentElement.style.setProperty('--accent-color', accentColor);
  }, [accentColor]);

  const toggleTheme = () => {
    setTheme(prev => {
      switch (prev) {
        case 'dark':
          return 'light';
        case 'light':
          return 'amoled';
        case 'amoled':
          return 'dark';
        default:
          return 'dark';
      }
    });
  };

  const setThemeValue = (newTheme) => {
    if (['dark', 'light', 'amoled'].includes(newTheme)) {
      setTheme(newTheme);
    }
  };

  const setAccentColorValue = (color) => {
    // Validate hex color
    if (/^#[0-9A-F]{6}$/i.test(color)) {
      setAccentColor(color);
    }
  };

  const getThemeClasses = () => {
    switch (theme) {
      case 'light':
        return {
          bg: 'bg-white',
          text: 'text-gray-900',
          card: 'bg-gray-50 border-gray-200',
          input: 'bg-white border-gray-300 text-gray-900',
        };
      case 'amoled':
        return {
          bg: 'bg-black',
          text: 'text-white',
          card: 'bg-gray-900 border-gray-800',
          input: 'bg-gray-900 border-gray-700 text-white',
        };
      default: // dark
        return {
          bg: 'bg-dark-900',
          text: 'text-white',
          card: 'bg-dark-800 border-dark-700',
          input: 'bg-dark-800 border-dark-600 text-white',
        };
    }
  };

  const value = {
    theme,
    accentColor,
    toggleTheme,
    setTheme: setThemeValue,
    setAccentColor: setAccentColorValue,
    getThemeClasses,
    isDark: theme === 'dark' || theme === 'amoled',
    isLight: theme === 'light',
    isAmoled: theme === 'amoled',
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};
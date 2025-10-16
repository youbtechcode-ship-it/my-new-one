import React, { useState } from 'react';
import { Search, X } from 'lucide-react';

const SearchBar = ({ onClose }) => {
  const [query, setQuery] = useState('');

  return (
    <div className="relative w-full">
      <div className="flex items-center space-x-3">
        <Search className="h-4 w-4 text-dark-400" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search users, posts, hashtags..."
          className="flex-1 bg-transparent text-white placeholder-dark-400 outline-none"
          autoFocus
        />
        <button
          onClick={onClose}
          className="p-1 hover:bg-dark-700 rounded transition-colors"
        >
          <X className="h-4 w-4 text-dark-400" />
        </button>
      </div>
    </div>
  );
};

export default SearchBar;
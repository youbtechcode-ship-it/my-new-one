import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { searchAPI, leaderboardAPI } from '../../utils/api';

function Explore() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState({ users: [], posts: [] });
  const [leaderboard, setLeaderboard] = useState([]);
  const [activeTab, setActiveTab] = useState('search');
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await searchAPI.search(query);
      setResults(response.data);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadLeaderboard = async () => {
    setLoading(true);
    try {
      const response = await leaderboardAPI.get();
      setLeaderboard(response.data);
    } catch (error) {
      console.error('Failed to load leaderboard:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="pb-20 lg:pb-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl p-6 mb-6"
      >
        <h1 className="text-2xl font-bold text-black mb-6 font-sf">Explore</h1>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="mb-6">
          <div className="flex gap-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search users, posts, or tags..."
              className="flex-1 px-4 py-3 bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-youbgram-blue text-black"
            />
            <motion.button
              type="submit"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="px-6 py-3 bg-youbgram-blue text-white rounded-lg font-medium"
            >
              Search
            </motion.button>
          </div>
        </form>

        {/* Tabs */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setActiveTab('search')}
            className={`px-4 py-2 rounded-lg font-medium ${
              activeTab === 'search'
                ? 'bg-youbgram-blue text-white'
                : 'bg-gray-100 text-gray-700'
            }`}
          >
            Search
          </button>
          <button
            onClick={() => {
              setActiveTab('leaderboard');
              if (leaderboard.length === 0) loadLeaderboard();
            }}
            className={`px-4 py-2 rounded-lg font-medium ${
              activeTab === 'leaderboard'
                ? 'bg-youbgram-blue text-white'
                : 'bg-gray-100 text-gray-700'
            }`}
          >
            Leaderboard
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center py-12">
            <div className="spinner"></div>
          </div>
        ) : activeTab === 'search' ? (
          <div>
            {/* Users Results */}
            {results.users.length > 0 && (
              <div className="mb-6">
                <h3 className="font-bold text-black mb-3">Users</h3>
                <div className="space-y-2">
                  {results.users.map((user) => (
                    <div
                      key={user.id}
                      className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg"
                    >
                      <div className="w-10 h-10 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold">
                        {user.username[0].toUpperCase()}
                      </div>
                      <div className="flex-1">
                        <p className="font-medium text-black">{user.username}</p>
                        <p className="text-sm text-gray-600">Level {user.level} • {user.xp} XP</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Posts Results */}
            {results.posts.length > 0 && (
              <div>
                <h3 className="font-bold text-black mb-3">Posts</h3>
                <div className="space-y-2">
                  {results.posts.map((post) => (
                    <div
                      key={post.id}
                      className="p-3 bg-gray-50 rounded-lg"
                    >
                      <p className="text-black">{post.text}</p>
                      <p className="text-sm text-gray-600 mt-1">
                        by {post.user.username}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {results.users.length === 0 && results.posts.length === 0 && query && (
              <div className="text-center py-12 text-gray-500">
                No results found
              </div>
            )}
          </div>
        ) : (
          <div>
            <h3 className="font-bold text-black mb-3">Top Users</h3>
            <div className="space-y-2">
              {leaderboard.map((user, index) => (
                <motion.div
                  key={user.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg"
                >
                  <div className="w-8 h-8 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold text-sm">
                    {index + 1}
                  </div>
                  <div className="w-10 h-10 bg-gray-300 rounded-full flex items-center justify-center text-white font-bold">
                    {user.username[0].toUpperCase()}
                  </div>
                  <div className="flex-1">
                    <p className="font-medium text-black">{user.username}</p>
                    <p className="text-sm text-gray-600">Level {user.level}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold text-youbgram-blue">{user.xp}</p>
                    <p className="text-xs text-gray-500">XP</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        )}
      </motion.div>
    </div>
  );
}

export default Explore;

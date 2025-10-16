import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../../context/AuthContext';
import { postAPI, analyticsAPI } from '../../utils/api';
import PostCard from '../Common/PostCard';

function Profile() {
  const { user, profile, updateProfile } = useAuth();
  const [myPosts, setMyPosts] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [bio, setBio] = useState('');

  useEffect(() => {
    if (profile) {
      setBio(profile.bio || '');
    }
    loadMyPosts();
    loadAnalytics();
  }, [profile]);

  const loadMyPosts = async () => {
    try {
      const response = await postAPI.getAll();
      const myPosts = (response.data.results || response.data).filter(
        p => p.user.id === user?.id
      );
      setMyPosts(myPosts);
    } catch (error) {
      console.error('Failed to load posts:', error);
    }
  };

  const loadAnalytics = async () => {
    try {
      const response = await analyticsAPI.get();
      setAnalytics(response.data);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    }
  };

  const handleSaveBio = async () => {
    const result = await updateProfile({ bio });
    if (result.success) {
      setIsEditing(false);
    }
  };

  if (!user || !profile) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="spinner"></div>
      </div>
    );
  }

  const xpProgress = (user.xp % 50) * 2;

  return (
    <div className="pb-20 lg:pb-6">
      {/* Profile Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl p-6 mb-6"
      >
        <div className="flex items-start gap-6">
          <div className="w-24 h-24 bg-youbgram-blue rounded-full flex items-center justify-center text-white text-4xl font-bold">
            {user.username[0].toUpperCase()}
          </div>

          <div className="flex-1">
            <h1 className="text-2xl font-bold text-black mb-1 font-sf">
              {user.username}
            </h1>
            <p className="text-gray-600 mb-4">{user.email}</p>

            {isEditing ? (
              <div className="space-y-2">
                <textarea
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-200 rounded-lg text-black"
                  maxLength={120}
                  rows={3}
                />
                <div className="flex gap-2">
                  <button
                    onClick={handleSaveBio}
                    className="px-4 py-2 bg-youbgram-blue text-white rounded-lg"
                  >
                    Save
                  </button>
                  <button
                    onClick={() => setIsEditing(false)}
                    className="px-4 py-2 bg-gray-200 text-black rounded-lg"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <>
                <p className="text-gray-700 mb-4">{profile.bio || 'No bio yet'}</p>
                <button
                  onClick={() => setIsEditing(true)}
                  className="px-4 py-2 bg-gray-100 text-black rounded-lg hover:bg-gray-200"
                >
                  Edit Profile
                </button>
              </>
            )}
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-4 mt-6 pt-6 border-t border-gray-200">
          <div className="text-center">
            <p className="text-2xl font-bold text-black">{myPosts.length}</p>
            <p className="text-sm text-gray-600">Posts</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-black">{profile.followers_count || 0}</p>
            <p className="text-sm text-gray-600">Followers</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-black">{profile.following_count || 0}</p>
            <p className="text-sm text-gray-600">Following</p>
          </div>
        </div>

        {/* XP Progress */}
        <div className="mt-6 pt-6 border-t border-gray-200">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700">Level {user.level}</span>
            <span className="text-sm text-gray-600">{user.xp} XP</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${xpProgress}%` }}
              transition={{ duration: 0.5, ease: 'easeOut' }}
              className="bg-youbgram-blue h-3 rounded-full"
            />
          </div>
        </div>

        {/* Weekly XP Chart */}
        {analytics && analytics.weekly_xp && (
          <div className="mt-6 pt-6 border-t border-gray-200">
            <h3 className="font-bold text-black mb-3">Weekly XP</h3>
            <div className="flex items-end gap-2 h-32">
              {Object.entries(analytics.weekly_xp).map(([day, xp]) => {
                const height = (xp / Math.max(...Object.values(analytics.weekly_xp))) * 100;
                return (
                  <div key={day} className="flex-1 flex flex-col items-center">
                    <motion.div
                      initial={{ height: 0 }}
                      animate={{ height: `${height}%` }}
                      className="w-full bg-youbgram-blue rounded-t"
                    />
                    <p className="text-xs text-gray-600 mt-2">{day.slice(0, 3)}</p>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </motion.div>

      {/* My Posts */}
      <h2 className="text-xl font-bold text-white mb-4">My Posts</h2>
      <div className="space-y-4">
        {myPosts.length === 0 ? (
          <div className="bg-white rounded-2xl p-12 text-center">
            <p className="text-gray-500">No posts yet</p>
          </div>
        ) : (
          myPosts.map((post) => <PostCard key={post.id} post={post} />)
        )}
      </div>
    </div>
  );
}

export default Profile;

import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useQuery } from 'react-query';
import { Plus, Heart, MessageCircle, Share, MoreHorizontal } from 'lucide-react';
import { postsAPI } from '../utils/api';
import PostCard from '../components/PostCard';
import CreatePostModal from '../components/CreatePostModal';
import AdCard from '../components/AdCard';

const HomePage = () => {
  const [showCreatePost, setShowCreatePost] = useState(false);
  const [page, setPage] = useState(1);

  // Fetch posts
  const { data: postsData, isLoading, error, refetch } = useQuery(
    ['posts', page],
    () => postsAPI.getPosts({ page, limit: 20 }),
    {
      keepPreviousData: true,
    }
  );

  const posts = postsData?.data?.results || [];

  const handleCreatePost = () => {
    setShowCreatePost(true);
  };

  const handlePostCreated = () => {
    setShowCreatePost(false);
    refetch();
  };

  if (isLoading && !posts.length) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <p className="text-red-400">Failed to load posts</p>
        <button
          onClick={() => refetch()}
          className="btn-primary mt-4"
        >
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      {/* Create Post Button */}
      <motion.button
        onClick={handleCreatePost}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        className="w-full bg-dark-800 hover:bg-dark-750 border border-dark-600 rounded-xl p-4 mb-6 transition-all duration-200 flex items-center space-x-3"
      >
        <div className="w-10 h-10 bg-primary-500 rounded-full flex items-center justify-center">
          <Plus className="h-5 w-5 text-black" />
        </div>
        <span className="text-dark-300">What's on your mind?</span>
      </motion.button>

      {/* Posts Feed */}
      <div className="space-y-6">
        {posts.map((post, index) => (
          <motion.div
            key={post.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
          >
            <PostCard post={post} />
          </motion.div>
        ))}

        {/* Load More */}
        {postsData?.data?.next && (
          <motion.button
            onClick={() => setPage(prev => prev + 1)}
            whileHover={{ scale: 1.02 }}
            className="w-full btn-secondary py-3"
          >
            Load More Posts
          </motion.button>
        )}
      </div>

      {/* Create Post Modal */}
      {showCreatePost && (
        <CreatePostModal
          onClose={() => setShowCreatePost(false)}
          onPostCreated={handlePostCreated}
        />
      )}
    </div>
  );
};

export default HomePage;
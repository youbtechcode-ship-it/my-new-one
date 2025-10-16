import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Heart, MessageCircle, Share, MoreHorizontal } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { postsAPI } from '../utils/api';
import toast from 'react-hot-toast';

const PostCard = ({ post }) => {
  const { user } = useAuth();
  const [isLiked, setIsLiked] = useState(post.is_liked);
  const [likesCount, setLikesCount] = useState(post.likes_count);
  const [isLiking, setIsLiking] = useState(false);

  const handleLike = async () => {
    if (isLiking) return;
    
    setIsLiking(true);
    try {
      if (isLiked) {
        await postsAPI.unlikePost(post.id);
        setIsLiked(false);
        setLikesCount(prev => prev - 1);
      } else {
        await postsAPI.likePost(post.id);
        setIsLiked(true);
        setLikesCount(prev => prev + 1);
        toast.success('Post liked!');
      }
    } catch (error) {
      console.error('Like error:', error);
      toast.error('Failed to like post');
    } finally {
      setIsLiking(false);
    }
  };

  const handleShare = async () => {
    try {
      await postsAPI.sharePost(post.id);
      toast.success('Post shared!');
    } catch (error) {
      console.error('Share error:', error);
      toast.error('Failed to share post');
    }
  };

  const formatTimeAgo = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);
    
    if (diffInSeconds < 60) return 'Just now';
    if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)}m`;
    if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)}h`;
    return `${Math.floor(diffInSeconds / 86400)}d`;
  };

  return (
    <motion.div
      whileHover={{ y: -2 }}
      className="bg-dark-800 rounded-xl border border-dark-700 overflow-hidden"
    >
      {/* Header */}
      <div className="p-4 pb-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <img
              src={post.user.profile?.avatar || '/default-avatar.png'}
              alt={post.user.username}
              className="w-10 h-10 rounded-full object-cover"
            />
            <div>
              <h3 className="font-medium text-white">{post.user.username}</h3>
              <p className="text-sm text-dark-400">{formatTimeAgo(post.created_at)}</p>
            </div>
          </div>
          <button className="p-2 hover:bg-dark-700 rounded-lg transition-colors">
            <MoreHorizontal className="h-4 w-4 text-dark-400" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="px-4 pb-2">
        <p className="text-white mb-3">{post.text}</p>
        
        {post.image && (
          <div className="mb-3 rounded-lg overflow-hidden">
            <img
              src={post.image}
              alt="Post content"
              className="w-full h-auto max-h-96 object-cover"
            />
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="px-4 py-3 border-t border-dark-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-6">
            <motion.button
              onClick={handleLike}
              disabled={isLiking}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              className={`flex items-center space-x-2 transition-colors ${
                isLiked ? 'text-red-500' : 'text-dark-400 hover:text-red-500'
              }`}
            >
              <Heart className={`h-5 w-5 ${isLiked ? 'fill-current' : ''}`} />
              <span className="text-sm font-medium">{likesCount}</span>
            </motion.button>

            <button className="flex items-center space-x-2 text-dark-400 hover:text-primary-500 transition-colors">
              <MessageCircle className="h-5 w-5" />
              <span className="text-sm font-medium">{post.comments_count}</span>
            </button>

            <motion.button
              onClick={handleShare}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              className="flex items-center space-x-2 text-dark-400 hover:text-primary-500 transition-colors"
            >
              <Share className="h-5 w-5" />
              <span className="text-sm font-medium">{post.shares_count}</span>
            </motion.button>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default PostCard;
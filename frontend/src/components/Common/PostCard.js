import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { postAPI } from '../../utils/api';

function PostCard({ post }) {
  const [liked, setLiked] = useState(post.is_liked);
  const [likesCount, setLikesCount] = useState(post.likes_count);
  const [showComments, setShowComments] = useState(false);
  const [comments, setComments] = useState([]);
  const [commentText, setCommentText] = useState('');

  const handleLike = async () => {
    try {
      if (liked) {
        await postAPI.unlike(post.id);
        setLikesCount(prev => Math.max(0, prev - 1));
      } else {
        await postAPI.like(post.id);
        setLikesCount(prev => prev + 1);
      }
      setLiked(!liked);
    } catch (error) {
      console.error('Failed to like/unlike:', error);
    }
  };

  const loadComments = async () => {
    if (comments.length === 0) {
      try {
        const response = await postAPI.getComments(post.id);
        setComments(response.data);
      } catch (error) {
        console.error('Failed to load comments:', error);
      }
    }
    setShowComments(!showComments);
  };

  const handleComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;

    try {
      const response = await postAPI.comment(post.id, commentText);
      setComments(prev => [response.data, ...prev]);
      setCommentText('');
    } catch (error) {
      console.error('Failed to comment:', error);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl overflow-hidden shadow-sm"
    >
      {/* User Header */}
      <div className="p-4 flex items-center gap-3">
        <div className="w-10 h-10 bg-youbgram-blue rounded-full flex items-center justify-center text-white font-bold">
          {post.user?.username?.[0]?.toUpperCase()}
        </div>
        <div>
          <p className="font-medium text-black">{post.user?.username}</p>
          <p className="text-xs text-gray-500">
            {new Date(post.created_at).toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* Post Image */}
      {post.image && (
        <img 
          src={post.image} 
          alt="Post" 
          className="w-full max-h-96 object-cover"
        />
      )}

      {/* Post Content */}
      <div className="p-4">
        <p className="text-black mb-3">{post.text}</p>

        {/* Actions */}
        <div className="flex items-center gap-6">
          <button
            onClick={handleLike}
            className="flex items-center gap-2 text-gray-600 hover:text-red-500 transition-colors"
          >
            <motion.span
              className="text-xl"
              animate={liked ? { scale: [1, 1.3, 1] } : {}}
              transition={{ duration: 0.3 }}
            >
              {liked ? '❤️' : '🤍'}
            </motion.span>
            <span className="text-sm font-medium">{likesCount}</span>
          </button>

          <button
            onClick={loadComments}
            className="flex items-center gap-2 text-gray-600 hover:text-youbgram-blue transition-colors"
          >
            <span className="text-xl">💬</span>
            <span className="text-sm font-medium">{post.comments_count}</span>
          </button>

          <button className="flex items-center gap-2 text-gray-600 hover:text-youbgram-blue transition-colors">
            <span className="text-xl">🔗</span>
            <span className="text-sm font-medium">{post.shares_count}</span>
          </button>
        </div>

        {/* Comments Section */}
        {showComments && (
          <div className="mt-4 pt-4 border-t border-gray-100">
            <form onSubmit={handleComment} className="mb-4">
              <input
                type="text"
                value={commentText}
                onChange={(e) => setCommentText(e.target.value)}
                placeholder="Add a comment..."
                className="w-full px-3 py-2 bg-gray-50 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-youbgram-blue text-black"
                maxLength={200}
              />
            </form>

            <div className="space-y-3 max-h-60 overflow-y-auto">
              {comments.map((comment) => (
                <div key={comment.id} className="flex gap-2">
                  <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center text-xs font-bold text-gray-600">
                    {comment.user?.username?.[0]?.toUpperCase()}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm">
                      <span className="font-medium text-black">{comment.user?.username}</span>{' '}
                      <span className="text-gray-700">{comment.text}</span>
                    </p>
                    <p className="text-xs text-gray-400 mt-1">
                      {new Date(comment.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </motion.div>
  );
}

export default PostCard;

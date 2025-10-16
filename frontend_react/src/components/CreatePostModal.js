import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Image, Smile } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { postsAPI } from '../utils/api';
import toast from 'react-hot-toast';

const CreatePostModal = ({ onClose, onPostCreated }) => {
  const { user } = useAuth();
  const [text, setText] = useState('');
  const [image, setImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImage(file);
      const reader = new FileReader();
      reader.onload = (e) => setImagePreview(e.target.result);
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim() && !image) return;

    setIsSubmitting(true);
    try {
      const formData = new FormData();
      formData.append('text', text);
      if (image) {
        formData.append('image', image);
      }

      await postsAPI.createPost(formData);
      toast.success('Post created successfully!');
      onPostCreated();
    } catch (error) {
      console.error('Create post error:', error);
      toast.error('Failed to create post');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
        onClick={onClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 20 }}
          className="bg-dark-800 rounded-2xl border border-dark-700 w-full max-w-md"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-dark-700">
            <h2 className="text-lg font-semibold text-white">Create Post</h2>
            <button
              onClick={onClose}
              className="p-2 hover:bg-dark-700 rounded-lg transition-colors"
            >
              <X className="h-5 w-5 text-dark-400" />
            </button>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="p-4">
            {/* User Info */}
            <div className="flex items-center space-x-3 mb-4">
              <img
                src={user?.profile?.avatar || '/default-avatar.png'}
                alt={user?.username}
                className="w-10 h-10 rounded-full object-cover"
              />
              <div>
                <h3 className="font-medium text-white">{user?.username}</h3>
                <p className="text-sm text-dark-400">Share your thoughts</p>
              </div>
            </div>

            {/* Text Input */}
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="What's on your mind?"
              className="w-full bg-transparent text-white placeholder-dark-400 resize-none outline-none text-lg"
              rows={4}
              maxLength={200}
            />

            {/* Image Preview */}
            {imagePreview && (
              <div className="mt-4 rounded-lg overflow-hidden">
                <img
                  src={imagePreview}
                  alt="Preview"
                  className="w-full h-48 object-cover"
                />
              </div>
            )}

            {/* Character Count */}
            <div className="flex justify-end mt-2">
              <span className="text-sm text-dark-400">
                {text.length}/200
              </span>
            </div>

            {/* Actions */}
            <div className="flex items-center justify-between mt-6">
              <div className="flex items-center space-x-4">
                <label className="cursor-pointer p-2 hover:bg-dark-700 rounded-lg transition-colors">
                  <Image className="h-5 w-5 text-primary-500" />
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleImageChange}
                    className="hidden"
                  />
                </label>
                <button
                  type="button"
                  className="p-2 hover:bg-dark-700 rounded-lg transition-colors"
                >
                  <Smile className="h-5 w-5 text-primary-500" />
                </button>
              </div>

              <motion.button
                type="submit"
                disabled={!text.trim() && !image || isSubmitting}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="btn-primary px-6 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isSubmitting ? (
                  <div className="flex items-center">
                    <div className="spinner mr-2"></div>
                    Posting...
                  </div>
                ) : (
                  'Post'
                )}
              </motion.button>
            </div>
          </form>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};

export default CreatePostModal;
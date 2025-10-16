import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { postAPI, adAPI } from '../../utils/api';
import { useWebSocket } from '../../context/WebSocketContext';
import PostCard from '../Common/PostCard';
import CreatePost from '../Common/CreatePost';
import AdCard from '../Common/AdCard';

function Home() {
  const [posts, setPosts] = useState([]);
  const [ads, setAds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreatePost, setShowCreatePost] = useState(false);
  const { connect, disconnect, feedUpdates } = useWebSocket();

  useEffect(() => {
    loadFeed();
    loadAds();

    // Connect to feed WebSocket
    const ws = connect('feed', (data) => {
      if (data.type === 'new_post') {
        setPosts(prev => [data.post, ...prev]);
      }
    });

    return () => {
      disconnect('feed');
    };
  }, []);

  useEffect(() => {
    if (feedUpdates.length > 0) {
      setPosts(prev => [...feedUpdates, ...prev]);
    }
  }, [feedUpdates]);

  const loadFeed = async () => {
    try {
      const response = await postAPI.getAll();
      setPosts(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to load feed:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadAds = async () => {
    try {
      const response = await adAPI.getAll();
      setAds(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to load ads:', error);
    }
  };

  const handlePostCreated = (newPost) => {
    setPosts(prev => [newPost, ...prev]);
    setShowCreatePost(false);
  };

  const injectAds = () => {
    const feedWithAds = [];
    posts.forEach((post, index) => {
      feedWithAds.push({ type: 'post', data: post, key: `post-${post.id}` });
      
      // Inject ad every 5 posts
      if ((index + 1) % 5 === 0 && ads.length > 0) {
        const adIndex = Math.floor((index + 1) / 5) % ads.length;
        feedWithAds.push({ 
          type: 'ad', 
          data: ads[adIndex], 
          key: `ad-${adIndex}-${index}` 
        });
      }
    });
    return feedWithAds;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="spinner"></div>
      </div>
    );
  }

  const feedItems = injectAds();

  return (
    <div className="pb-20 lg:pb-6">
      {/* Create Post Button */}
      <motion.button
        onClick={() => setShowCreatePost(true)}
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        className="fixed bottom-20 lg:bottom-6 right-6 w-14 h-14 bg-youbgram-blue rounded-full flex items-center justify-center text-white text-2xl shadow-lg z-40"
      >
        +
      </motion.button>

      {/* Create Post Modal */}
      {showCreatePost && (
        <CreatePost
          onClose={() => setShowCreatePost(false)}
          onPostCreated={handlePostCreated}
        />
      )}

      {/* Feed */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-white mb-6 font-sf">Feed</h2>
        
        {feedItems.length === 0 ? (
          <div className="bg-white rounded-2xl p-12 text-center">
            <p className="text-gray-500">No posts yet. Create your first post!</p>
          </div>
        ) : (
          feedItems.map((item) => {
            if (item.type === 'post') {
              return <PostCard key={item.key} post={item.data} />;
            } else {
              return <AdCard key={item.key} ad={item.data} />;
            }
          })
        )}
      </div>
    </div>
  );
}

export default Home;

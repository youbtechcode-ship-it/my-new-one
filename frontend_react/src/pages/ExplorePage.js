import React from 'react';
import { motion } from 'framer-motion';

const ExplorePage = () => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-4xl mx-auto px-4 py-6"
    >
      <div className="text-center">
        <h1 className="text-3xl font-bold text-white mb-4">Explore</h1>
        <p className="text-dark-400">Discover new content and people...</p>
      </div>
    </motion.div>
  );
};

export default ExplorePage;
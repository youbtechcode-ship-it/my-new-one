import React from 'react';
import { motion } from 'framer-motion';
import { adAPI } from '../../utils/api';

function AdCard({ ad }) {
  const handleClick = async () => {
    try {
      const response = await adAPI.click(ad.id);
      window.open(response.data.link, '_blank');
    } catch (error) {
      console.error('Failed to track ad click:', error);
      window.open(ad.link, '_blank');
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl overflow-hidden shadow-sm cursor-pointer"
      onClick={handleClick}
    >
      <div className="relative">
        <img 
          src={ad.image} 
          alt={ad.title} 
          className="w-full h-64 object-cover"
        />
        <div className="absolute top-3 right-3 bg-black bg-opacity-70 text-white px-3 py-1 rounded-full text-xs">
          Sponsored
        </div>
      </div>

      <div className="p-4">
        <h3 className="font-bold text-black mb-1">{ad.title}</h3>
        <p className="text-gray-600 text-sm">{ad.caption}</p>
      </div>
    </motion.div>
  );
}

export default AdCard;

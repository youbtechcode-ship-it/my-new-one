import React from 'react';
import { motion } from 'framer-motion';
import { ExternalLink } from 'lucide-react';

const AdCard = ({ ad }) => {
  const handleClick = () => {
    window.open(ad.link, '_blank');
  };

  return (
    <motion.div
      whileHover={{ y: -2 }}
      className="bg-dark-800 rounded-xl border border-dark-700 overflow-hidden relative"
    >
      {/* Sponsored Badge */}
      <div className="absolute top-2 right-2 z-10">
        <span className="bg-primary-500 text-black text-xs font-bold px-2 py-1 rounded-full">
          Sponsored
        </span>
      </div>

      {/* Ad Content */}
      <div className="p-4">
        <h3 className="font-semibold text-white mb-2">{ad.title}</h3>
        <p className="text-dark-300 text-sm mb-3">{ad.caption}</p>
        
        {ad.image && (
          <div className="mb-3 rounded-lg overflow-hidden">
            <img
              src={ad.image}
              alt={ad.title}
              className="w-full h-48 object-cover"
            />
          </div>
        )}

        <motion.button
          onClick={handleClick}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="w-full flex items-center justify-center space-x-2 bg-primary-500 hover:bg-primary-600 text-black font-medium py-2 px-4 rounded-lg transition-colors"
        >
          <span>Learn More</span>
          <ExternalLink className="h-4 w-4" />
        </motion.button>
      </div>
    </motion.div>
  );
};

export default AdCard;
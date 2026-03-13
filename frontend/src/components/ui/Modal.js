import React from 'react';

export default function Modal({ isOpen, onClose, title, children, size = 'medium', hideCloseButton = false, disableBackdropClose = false }) {
  if (!isOpen) return null;

  const getSizeClasses = () => {
    switch (size) {
      case 'small':
        return 'max-w-md';
      case 'large':
        return 'max-w-4xl';
      case 'xl':
        return 'max-w-6xl';
      case 'full':
        return 'w-full h-full max-w-none max-h-none';
      default:
        return 'max-w-2xl';
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 transition-opacity"
        onClick={disableBackdropClose ? undefined : onClose}
      ></div>

      {/* Modal Container */}
      <div className={`flex min-h-full ${size === 'full' ? 'p-0' : 'items-center justify-center p-4'}`}>
        <div className={`relative bg-gray-900 ${size === 'full' ? 'rounded-none' : 'rounded-2xl'} shadow-2xl w-full ${getSizeClasses()} ${size === 'full' ? 'h-full' : 'max-h-[90vh]'} overflow-hidden`}>
          {/* Header */}
          <div className="flex items-center justify-between p-6 border-b border-gray-700">
            <h2 className="text-xl font-bold text-white">{title}</h2>
            {!hideCloseButton && (
              <button
                onClick={onClose}
                className="p-2 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800 transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            )}
          </div>

          {/* Content */}
          <div className={`${size === 'full' ? 'p-0' : 'p-6'} overflow-y-auto ${size === 'full' ? 'h-full' : 'max-h-[calc(90vh-120px)]'}`}>
            {children}
          </div>
        </div>
      </div>
    </div>
  );
} 
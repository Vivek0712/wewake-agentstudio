import React from 'react';

const Button = ({ 
  children, 
  variant = 'primary', 
  size = 'medium', 
  disabled = false, 
  loading = false,
  onClick,
  type = 'button',
  className = '',
  style = {},
  ...props 
}) => {
  const baseClasses = `
    inline-flex items-center justify-center gap-2 font-semibold rounded-lg
    transition-all duration-200 border-0 cursor-pointer
    focus:outline-none focus:ring-2 focus:ring-offset-2
    ${disabled || loading ? 'opacity-60 cursor-not-allowed' : ''}
  `;

  const variants = {
    primary: `
      bg-gradient-to-r from-cyan-500 to-blue-600 text-white
      hover:from-cyan-600 hover:to-blue-700 
      focus:ring-cyan-500 shadow-lg hover:shadow-xl
      ${!disabled && !loading ? 'hover:scale-105' : ''}
    `,
    secondary: `
      bg-gradient-to-r from-slate-500 to-slate-600 text-white
      hover:from-slate-600 hover:to-slate-700 
      focus:ring-slate-500 shadow-lg hover:shadow-xl
      ${!disabled && !loading ? 'hover:scale-105' : ''}
    `,
    outline: `
      bg-transparent text-cyan-600 border-2 border-cyan-500
      hover:bg-cyan-50 hover:border-cyan-600
      focus:ring-cyan-500
    `,
    ghost: `
      bg-transparent text-slate-600 
      hover:bg-slate-100 hover:text-slate-700
      focus:ring-slate-500
    `,
    danger: `
      bg-gradient-to-r from-red-500 to-red-600 text-white
      hover:from-red-600 hover:to-red-700 
      focus:ring-red-500 shadow-lg hover:shadow-xl
      ${!disabled && !loading ? 'hover:scale-105' : ''}
    `,
    success: `
      bg-gradient-to-r from-emerald-500 to-green-600 text-white
      hover:from-emerald-600 hover:to-green-700 
      focus:ring-emerald-500 shadow-lg hover:shadow-xl
      ${!disabled && !loading ? 'hover:scale-105' : ''}
    `
  };

  const sizes = {
    small: 'px-3 py-2 text-sm',
    medium: 'px-6 py-3 text-base',
    large: 'px-8 py-4 text-lg'
  };

  const combinedClasses = `${baseClasses} ${variants[variant]} ${sizes[size]} ${className}`;

  return (
    <button
      type={type}
      disabled={disabled || loading}
      onClick={disabled || loading ? undefined : onClick}
      className={combinedClasses}
      style={style}
      {...props}
    >
      {loading && (
        <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="m4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      )}
      {children}
    </button>
  );
};

export default Button; 
import React from 'react';

const Card = ({ 
  children, 
  title, 
  subtitle,
  hover = false,
  padding = 'medium',
  className = '',
  style = {},
  onClick,
  ...props 
}) => {
  const baseStyles = {
    background: '#23272E',
    borderRadius: 12,
    boxShadow: '0 2px 12px #1118',
    color: '#ECEFF4',
    display: 'flex',
    flexDirection: 'column',
    transition: hover ? 'all 0.2s ease' : 'none',
    cursor: onClick ? 'pointer' : 'default',
    ...style,
  };

  const paddingStyles = {
    small: { padding: 16 },
    medium: { padding: 24 },
    large: { padding: 32 },
    none: { padding: 0 },
  };

  const hoverStyles = hover ? {
    ':hover': {
      transform: 'translateY(-2px)',
      boxShadow: '0 4px 24px #1119',
    }
  } : {};

  const cardStyles = {
    ...baseStyles,
    ...paddingStyles[padding],
    ...hoverStyles,
  };

  return (
    <div
      style={cardStyles}
      className={className}
      onClick={onClick}
      {...props}
      onMouseEnter={hover ? (e) => {
        e.target.style.transform = 'translateY(-2px)';
        e.target.style.boxShadow = '0 4px 24px #1119';
      } : undefined}
      onMouseLeave={hover ? (e) => {
        e.target.style.transform = 'translateY(0)';
        e.target.style.boxShadow = '0 2px 12px #1118';
      } : undefined}
    >
      {(title || subtitle) && (
        <div style={{ marginBottom: title && subtitle ? 16 : title ? 12 : 8 }}>
          {title && (
            <h3 style={{ 
              color: '#A3BE8C', 
              fontSize: 20, 
              fontWeight: 700,
              margin: 0,
              marginBottom: subtitle ? 4 : 0
            }}>
              {title}
            </h3>
          )}
          {subtitle && (
            <p style={{ 
              color: '#D8DEE9', 
              fontSize: 14, 
              margin: 0,
              opacity: 0.8
            }}>
              {subtitle}
            </p>
          )}
        </div>
      )}
      {children}
    </div>
  );
};

export default Card; 
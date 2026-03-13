import React from 'react';

const Input = ({ 
  label,
  error,
  hint,
  required = false,
  type = 'text',
  placeholder,
  value,
  onChange,
  disabled = false,
  className = '',
  style = {},
  ...props 
}) => {
  return (
    <div className={`flex flex-col gap-2 w-full ${className}`}>
      {label && (
        <label className="flex items-center gap-1 text-sm font-semibold text-gray-300">
          {label}
          {required && <span className="text-red-400">*</span>}
        </label>
      )}
      
      <input
        type={type}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        disabled={disabled}
        className={`
          px-4 py-3 rounded-lg border-2 text-white font-medium bg-gray-800
          transition-all duration-200 outline-none
          ${error 
            ? 'border-red-500 bg-red-900/20 focus:border-red-400 focus:bg-red-900/30' 
            : 'border-gray-600 bg-gray-800 focus:border-cyan-500 focus:bg-gray-700 hover:border-gray-500'
          }
          ${disabled 
            ? 'opacity-60 cursor-not-allowed bg-gray-900' 
            : ''
          }
          placeholder:text-gray-400
        `}
        style={style}
        {...props}
      />
      
      {hint && !error && (
        <span className="text-xs text-gray-400 italic">{hint}</span>
      )}
      
      {error && (
        <span className="text-sm text-red-400 font-medium">{error}</span>
      )}
    </div>
  );
};

const TextArea = ({ 
  label,
  error,
  hint,
  required = false,
  placeholder,
  value,
  onChange,
  disabled = false,
  rows = 4,
  className = '',
  style = {},
  ...props 
}) => {
  return (
    <div className={`flex flex-col gap-2 w-full ${className}`}>
      {label && (
        <label className="flex items-center gap-1 text-sm font-semibold text-gray-300">
          {label}
          {required && <span className="text-red-400">*</span>}
        </label>
      )}
      
      <textarea
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        disabled={disabled}
        rows={rows}
        className={`
          px-4 py-3 rounded-lg border-2 text-white font-medium bg-gray-800
          transition-all duration-200 outline-none resize-vertical
          ${error 
            ? 'border-red-500 bg-red-900/20 focus:border-red-400 focus:bg-red-900/30' 
            : 'border-gray-600 bg-gray-800 focus:border-cyan-500 focus:bg-gray-700 hover:border-gray-500'
          }
          ${disabled 
            ? 'opacity-60 cursor-not-allowed bg-gray-900' 
            : ''
          }
          placeholder:text-gray-400
        `}
        style={style}
        {...props}
      />
      
      {hint && !error && (
        <span className="text-xs text-gray-400 italic">{hint}</span>
      )}
      
      {error && (
        <span className="text-sm text-red-400 font-medium">{error}</span>
      )}
    </div>
  );
};

const Select = ({ 
  label,
  error,
  hint,
  required = false,
  placeholder = 'Select an option...',
  value,
  onChange,
  disabled = false,
  options = [],
  className = '',
  style = {},
  ...props 
}) => {
  return (
    <div className={`flex flex-col gap-2 w-full ${className}`}>
      {label && (
        <label className="flex items-center gap-1 text-sm font-semibold text-gray-300">
          {label}
          {required && <span className="text-red-400">*</span>}
        </label>
      )}
      
      <select
        value={value}
        onChange={onChange}
        disabled={disabled}
        className={`
          px-4 py-3 rounded-lg border-2 text-white font-medium bg-gray-800
          transition-all duration-200 outline-none cursor-pointer
          ${error 
            ? 'border-red-500 bg-red-900/20 focus:border-red-400 focus:bg-red-900/30' 
            : 'border-gray-600 bg-gray-800 focus:border-cyan-500 focus:bg-gray-700 hover:border-gray-500'
          }
          ${disabled 
            ? 'opacity-60 cursor-not-allowed bg-gray-900' 
            : ''
          }
        `}
        style={style}
        {...props}
      >
        <option value="" disabled className="text-gray-400">
          {placeholder}
        </option>
        {options.map((option, index) => (
          <option 
            key={index} 
            value={option.value || option}
            className="text-white bg-gray-800"
          >
            {option.label || option}
          </option>
        ))}
      </select>
      
      {hint && !error && (
        <span className="text-xs text-gray-400 italic">{hint}</span>
      )}
      
      {error && (
        <span className="text-sm text-red-400 font-medium">{error}</span>
      )}
    </div>
  );
};

export { Input, TextArea, Select }; 
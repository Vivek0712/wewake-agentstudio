import React, { useState, useEffect, useRef } from 'react';

const CodeEditor = ({ 
  value = '', 
  onChange, 
  language = 'python', 
  placeholder = 'Enter your code here...',
  rows = 10,
  style = {},
  ...props 
}) => {
  const textareaRef = useRef(null);
  const [isFocused, setIsFocused] = useState(false);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px';
    }
  }, [value]);

  const handleChange = (e) => {
    if (onChange) {
      onChange(e);
    }
  };

  const handleKeyDown = (e) => {
    // Auto-indent on Enter
    if (e.key === 'Enter') {
      const start = e.target.selectionStart;
      const end = e.target.selectionEnd;
      const currentValue = e.target.value;
      
      // Get the current line
      const lines = currentValue.split('\n');
      const currentLineIndex = currentValue.substring(0, start).split('\n').length - 1;
      const currentLine = lines[currentLineIndex];
      
      // Calculate indentation
      const match = currentLine.match(/^(\s*)/);
      const currentIndent = match ? match[1] : '';
      
      // Check if line ends with colon (Python block)
      if (currentLine.trim().endsWith(':')) {
        const newIndent = currentIndent + '    ';
        const newValue = currentValue.substring(0, start) + '\n' + newIndent + currentValue.substring(end);
        e.target.value = newValue;
        e.target.selectionStart = start + 1 + newIndent.length;
        e.target.selectionEnd = start + 1 + newIndent.length;
        e.preventDefault();
        handleChange(e);
        return;
      }
      
      // Regular indentation
      const newValue = currentValue.substring(0, start) + '\n' + currentIndent + currentValue.substring(end);
      e.target.value = newValue;
      e.target.selectionStart = start + 1 + currentIndent.length;
      e.target.selectionEnd = start + 1 + currentIndent.length;
      e.preventDefault();
      handleChange(e);
    }
  };

  return (
    <div style={{ position: 'relative' }}>
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        pointerEvents: 'none',
        zIndex: 1,
        padding: '12px 16px',
        fontFamily: 'Monaco, Menlo, "Ubuntu Mono", monospace',
        fontSize: 14,
        lineHeight: 1.5,
        color: 'transparent',
        whiteSpace: 'pre-wrap',
        wordWrap: 'break-word',
        overflow: 'hidden'
      }}>
        {value || placeholder}
      </div>
      <textarea
        ref={textareaRef}
        value={value}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        onFocus={() => setIsFocused(true)}
        onBlur={() => setIsFocused(false)}
        placeholder={placeholder}
        style={{
          width: '100%',
          minHeight: `${rows * 24}px`,
          padding: '12px 16px',
          borderRadius: 8,
          border: isFocused ? '2px solid #61dafb' : '1px solid #3B4252',
          background: '#1E1E1E',
          color: '#D8DEE9',
          fontSize: 14,
          lineHeight: 1.5,
          fontFamily: 'Monaco, Menlo, "Ubuntu Mono", monospace',
          resize: 'vertical',
          position: 'relative',
          zIndex: 2,
          ...style
        }}
        {...props}
      />
      <div style={{
        position: 'absolute',
        top: 8,
        right: 8,
        background: '#2E3440',
        color: '#6B7280',
        padding: '2px 6px',
        borderRadius: 4,
        fontSize: 10,
        fontWeight: 600,
        zIndex: 3
      }}>
        {language.toUpperCase()}
      </div>
    </div>
  );
};

export default CodeEditor; 
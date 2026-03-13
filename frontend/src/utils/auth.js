/**
 * Authentication utility functions
 */

/**
 * Get the current authentication token from localStorage
 * Compatible with AuthContext token storage
 * @returns {string|null} The access token or null if not found
 */
export const getAuthToken = () => {
  try {
    const tokens = localStorage.getItem('authTokens');
    if (tokens) {
      const parsedTokens = JSON.parse(tokens);
      return parsedTokens.access_token || null;
    }
    return null;
  } catch (error) {
    console.error('Error parsing stored tokens:', error);
    return null;
  }
};

/**
 * Check if user is authenticated
 * @returns {boolean} True if user has a valid token
 */
export const isAuthenticated = () => {
  const token = getAuthToken();
  return token !== null && token !== undefined;
};

/**
 * Get authorization header for API calls
 * @returns {Object} Headers object with Authorization if token exists
 */
export const getAuthHeaders = () => {
  const token = getAuthToken();
  const headers = {
    'Content-Type': 'application/json',
  };
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  return headers;
};

/**
 * Validate token format (basic check)
 * @param {string} token - The token to validate
 * @returns {boolean} True if token has correct format
 */
export const validateTokenFormat = (token) => {
  if (!token || typeof token !== 'string') {
    return false;
  }
  
  // JWT tokens should have 3 segments separated by dots
  const segments = token.split('.');
  return segments.length === 3;
};

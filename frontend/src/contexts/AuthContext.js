import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { API_BASE_URL } from '../utils/constants/api';

// Guest User Auth Context - Users identified by Name and Email only
export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Clear error helper
  const clearError = useCallback(() => setError(null), []);

  // Get user info from sessionStorage (session-based, cleared on browser close or sign out)
  const getUserInfo = useCallback(() => {
    try {
      const userInfo = sessionStorage.getItem('wewake_user_info');
      return userInfo ? JSON.parse(userInfo) : null;
    } catch (error) {
      console.error('Error parsing user info:', error);
      return null;
    }
  }, []);

  // Store user info in sessionStorage (not persisted across browser sessions)
  const storeUserInfo = useCallback((userInfo) => {
    sessionStorage.setItem('wewake_user_info', JSON.stringify(userInfo));
  }, []);

  // Remove user info (sign out - clears session)
  const removeUserInfo = useCallback(() => {
    sessionStorage.removeItem('wewake_user_info');
    setUser(null);
  }, []);

  // Update user info (for when user updates name/email)
  const updateUserInfo = useCallback(async (name, email) => {
    setLoading(true);
    clearError();
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/collect`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name: name.trim(), email: email.trim() }),
      });

      const data = await response.json();

      if (data.success) {
        const userInfo = {
          user_id: data.user_id,
          name: name.trim(),
          email: email.trim(),
          timestamp: new Date().toISOString(),
        };

        storeUserInfo(userInfo);
        setUser(userInfo);
        return { success: true, user: userInfo };
      } else {
        setError(data.error || 'Failed to update user information');
        return { success: false, error: data.error || 'Failed to update user information' };
      }
    } catch (err) {
      const errorMessage = err.message || 'Network error';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  }, [API_BASE_URL, clearError, storeUserInfo]);

  // Sign out (clear user info)
  const signOut = useCallback(() => {
    removeUserInfo();
  }, [removeUserInfo]);

  // Get current user info
  const getCurrentUser = useCallback(() => {
    const userInfo = getUserInfo();
    if (userInfo) {
      setUser(userInfo);
      return userInfo;
    }
    return null;
  }, [getUserInfo]);

  // Check user status on mount
  useEffect(() => {
    setLoading(true);
    const userInfo = getUserInfo();
    if (userInfo) {
      setUser(userInfo);
    } else {
      setUser(null);
    }
    setLoading(false);
  }, [getUserInfo]);

  // Context value
  const value = {
    // State
    user,
    isAuthenticated: !!user,
    isLoading: loading,
    error,

    // Actions
    updateUserInfo,
    signOut,
    getCurrentUser,
    clearError,
    
    // User info helpers
    getUserInfo,
    storeUserInfo,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

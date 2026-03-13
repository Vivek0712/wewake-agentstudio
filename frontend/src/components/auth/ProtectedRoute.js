import React from 'react';
import { useAuth } from '../../contexts/AuthContext';

export default function ProtectedRoute({ 
  children, 
  fallback = null, 
  allowUnauthenticated = false,
  loadingComponent = null 
}) {
  const { isAuthenticated, isLoading, user } = useAuth();

  // Show loading component while checking authentication
  if (isLoading) {
    if (loadingComponent) {
      return loadingComponent;
    }
    
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  // If authentication is required but user is not authenticated
  if (!allowUnauthenticated && !isAuthenticated) {
    if (fallback) {
      return fallback;
    }
    
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="max-w-md w-full space-y-8 p-8">
          <div className="text-center">
            <div className="text-6xl mb-4">🔒</div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Authentication Required</h2>
            <p className="text-gray-600 mb-6">
              Please sign in to access this page. This area is reserved for authenticated users only.
            </p>
            <div className="space-y-3">
              <div className="text-sm text-gray-500">
                You need to be signed in to:
              </div>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Create and manage workflows</li>
                <li>• Build custom agents</li>
                <li>• Access your dashboard</li>
                <li>• Save your preferences</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // If user is authenticated or authentication is not required, render children
  return children;
} 
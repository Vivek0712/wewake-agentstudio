import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import './App.css';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { LoginForm } from './components/auth/LoginForm';
import { RegisterForm } from './components/auth/RegisterForm';
import { UserProfile } from './components/auth/UserProfile';
import ProtectedRoute from './components/auth/ProtectedRoute';
import Marketplace from './components/Marketplace/Marketplace';
import WorkflowsDashboard from './components/workflows/WorkflowsDashboard';
import LibraryDashboard from './components/Library/LibraryDashboard';
import WorkflowDebug from './components/workflows/WorkflowDebug';
// import Button from './components/ui/Button';
import HomePage from './pages/HomePage';

// Navbar Component
function Navbar() {
  const location = useLocation();
  const { user, isAuthenticated, signOut, isLoading } = useAuth();
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [showProfileModal, setShowProfileModal] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleSignOut = async () => {
    await signOut();
  };

  return (
    <>
      <nav className="bg-gradient-to-r from-slate-800 via-slate-700 to-slate-800 shadow-2xl border-b border-slate-600">
        <div className="container mx-auto px-4 sm:px-6 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-8">
              <Link to="/" className="flex items-center space-x-3 text-xl sm:text-2xl font-bold text-white hover:text-cyan-400 transition-colors">
                <span className="text-2xl sm:text-3xl">🤖</span>
                <span className="hidden sm:block">WeWake Agent Studio</span>
                <span className="sm:hidden">WeWake</span>
              </Link>
              
              <div className="hidden lg:flex space-x-6">
                <Link 
                  to="/" 
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    location.pathname === '/' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Home
                </Link>
                <Link 
                  to="/workflows" 
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    location.pathname === '/workflows' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Workflows
                </Link>
                <Link 
                  to="/library" 
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    location.pathname === '/library' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Library
                </Link>
                <Link 
                  to="/marketplace" 
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    location.pathname === '/marketplace' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Marketplace
                </Link>

              </div>
            </div>

            <div className="flex items-center space-x-2 sm:space-x-4">
              {isAuthenticated ? (
                <>
                  <span className="hidden sm:block text-slate-300 text-sm">
                    Welcome, {user?.given_name || user?.token_payload?.given_name || user?.username || 'User'}!
                  </span>
                  <button
                    onClick={() => setShowProfileModal(true)}
                    className="px-3 sm:px-4 py-2 text-slate-300 hover:text-white hover:bg-slate-600 rounded-lg transition-all text-sm"
                    disabled={isLoading}
                  >
                    Profile
                  </button>
                  <button
                    onClick={handleSignOut}
                    className="px-3 sm:px-4 py-2 text-slate-300 hover:text-white hover:bg-slate-600 rounded-lg transition-all text-sm"
                    disabled={isLoading}
                  >
                    {isLoading ? 'Signing Out...' : 'Sign Out'}
                  </button>
                </>
              ) : (
                <>
                  <button
                    onClick={() => setShowLoginModal(true)}
                    className="px-3 sm:px-6 py-2 text-white border border-cyan-400 hover:bg-cyan-400 hover:text-slate-900 rounded-lg transition-all font-medium text-sm"
                    disabled={isLoading}
                  >
                    Sign In
                  </button>
                  <button
                    onClick={() => setShowRegisterModal(true)}
                    className="px-3 sm:px-6 py-2 bg-gradient-to-r from-cyan-500 to-blue-500 text-white hover:from-cyan-600 hover:to-blue-600 rounded-lg transition-all font-medium shadow-lg text-sm"
                    disabled={isLoading}
                  >
                    Sign Up
                  </button>
                </>
              )}
              
              {/* Mobile menu button */}
              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="lg:hidden p-2 text-slate-300 hover:text-white hover:bg-slate-600 rounded-lg transition-all"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              </button>
            </div>
          </div>
          
          {/* Mobile menu */}
          {mobileMenuOpen && (
            <div className="lg:hidden mt-4 pb-4 border-t border-slate-600 pt-4">
              <div className="flex flex-col space-y-2">
                <Link 
                  to="/" 
                  onClick={() => setMobileMenuOpen(false)}
                  className={`px-4 py-3 rounded-lg font-medium transition-all ${
                    location.pathname === '/' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Home
                </Link>
                <Link 
                  to="/workflows" 
                  onClick={() => setMobileMenuOpen(false)}
                  className={`px-4 py-3 rounded-lg font-medium transition-all ${
                    location.pathname === '/workflows' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Workflows
                </Link>
                <Link 
                  to="/library" 
                  onClick={() => setMobileMenuOpen(false)}
                  className={`px-4 py-3 rounded-lg font-medium transition-all ${
                    location.pathname === '/library' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Library
                </Link>
                <Link 
                  to="/marketplace" 
                  onClick={() => setMobileMenuOpen(false)}
                  className={`px-4 py-3 rounded-lg font-medium transition-all ${
                    location.pathname === '/marketplace' 
                      ? 'bg-cyan-500 text-white shadow-lg' 
                      : 'text-slate-300 hover:text-white hover:bg-slate-600'
                  }`}
                >
                  Marketplace
                </Link>

              </div>
            </div>
          )}
        </div>
      </nav>

      {/* Authentication Modals */}
      <LoginForm
        isOpen={showLoginModal}
        onClose={() => setShowLoginModal(false)}
        onSwitchToRegister={() => {
          setShowLoginModal(false);
          setShowRegisterModal(true);
        }}
        onSwitchToForgotPassword={() => {
          // TODO: Implement forgot password modal
          console.log('Forgot password clicked');
        }}
      />

      <RegisterForm
        isOpen={showRegisterModal}
        onClose={() => setShowRegisterModal(false)}
        onSwitchToLogin={() => {
          setShowRegisterModal(false);
          setShowLoginModal(true);
        }}
      />

      <UserProfile
        isOpen={showProfileModal}
        onClose={() => setShowProfileModal(false)}
      />
    </>
  );
}

// Main App Component
function AppContent() {
  return (
    <Router future={{ v7_relativeSplatPath: true }}>
      <div className="App">
        <Navbar />
        <Routes>
          {/* Public routes - accessible without authentication */}
          <Route path="/" element={<HomePage />} />
          <Route path="/marketplace" element={<Marketplace />} />
          <Route path="/library" element={<ProtectedRoute><LibraryDashboard /></ProtectedRoute>} />
          
                      {/* Protected routes - require authentication */}
            <Route 
              path="/workflows" 
              element={
                <ProtectedRoute>
                  <WorkflowsDashboard />
                </ProtectedRoute>
              } 
            />
            
            {/* Debug route - temporary */}
            <Route 
              path="/debug" 
              element={
                <ProtectedRoute>
                  <WorkflowDebug />
                </ProtectedRoute>
              } 
            />

        </Routes>
      </div>
    </Router>
  );
}

// App with AuthProvider
function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;

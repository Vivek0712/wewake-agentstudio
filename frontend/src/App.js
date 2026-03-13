import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import './App.css';
import Marketplace from './components/Marketplace/Marketplace';
import WorkflowsDashboard from './components/workflows/WorkflowsDashboard';
import LibraryDashboard from './components/Library/LibraryDashboard';
import HomePage from './pages/HomePage';
import UserInfoModal from './components/UserInfoModal';

// Navbar Component (No Authentication)
function Navbar({ onSignOut }) {
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [userInfo, setUserInfo] = useState(null);

  useEffect(() => {
    // Load user info from sessionStorage (session-based)
    const storedUserInfo = sessionStorage.getItem('wewake_user_info');
    if (storedUserInfo) {
      try {
        setUserInfo(JSON.parse(storedUserInfo));
      } catch (e) {
        console.error('Error parsing user info:', e);
      }
    }
  }, []);

  // Listen for changes in sessionStorage (for real-time updates)
  useEffect(() => {
    const handleStorageChange = () => {
      const storedUserInfo = sessionStorage.getItem('wewake_user_info');
      if (storedUserInfo) {
        try {
          setUserInfo(JSON.parse(storedUserInfo));
        } catch (e) {
          setUserInfo(null);
        }
      } else {
        setUserInfo(null);
      }
    };

    window.addEventListener('storage', handleStorageChange);
    // Also listen to custom event for same-window updates
    window.addEventListener('userInfoChanged', handleStorageChange);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
      window.removeEventListener('userInfoChanged', handleStorageChange);
    };
  }, []);

  return (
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
                Studio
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
            {userInfo ? (
              <>
                <span className="hidden sm:block text-slate-300 text-sm">
                  👋 {userInfo.name}
                </span>
                <button
                  onClick={onSignOut}
                  className="hidden sm:block px-3 py-1.5 bg-red-500/20 text-red-300 hover:bg-red-500/30 border border-red-500/40 rounded-lg text-sm font-medium transition-all"
                  title="Sign out and enter new information"
                >
                  Sign Out
                </button>
              </>
            ) : (
              <span className="hidden sm:block text-slate-400 text-sm italic">
                Not signed in
              </span>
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
              {userInfo && (
                <div className="px-4 py-2 text-slate-300 text-sm border-b border-slate-600 mb-2">
                  👋 {userInfo.name}
                  <div className="text-xs text-slate-400 mt-1">{userInfo.email}</div>
                </div>
              )}
              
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
                Studio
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
              
              {userInfo && (
                <button
                  onClick={() => {
                    setMobileMenuOpen(false);
                    onSignOut();
                  }}
                  className="mt-2 px-4 py-3 bg-red-500/20 text-red-300 hover:bg-red-500/30 border border-red-500/40 rounded-lg font-medium transition-all"
                >
                  🚪 Sign Out
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}

// Main App Component (No Authentication)
function App() {
  const [showUserInfoModal, setShowUserInfoModal] = useState(false);
  const [userInfo, setUserInfo] = useState(null);

  useEffect(() => {
    // Check if user info exists in sessionStorage (session-based, cleared on browser close)
    const storedUserInfo = sessionStorage.getItem('wewake_user_info');
    if (storedUserInfo) {
      try {
        setUserInfo(JSON.parse(storedUserInfo));
      } catch (e) {
        console.error('Error parsing user info:', e);
        // Show modal if parsing fails
        setShowUserInfoModal(true);
      }
    } else {
      // Show modal if no user info (new session or signed out)
      setShowUserInfoModal(true);
    }
  }, []);

  const handleUserInfoSubmit = (info) => {
    setUserInfo(info);
    setShowUserInfoModal(false);
    // Dispatch custom event to notify other components
    window.dispatchEvent(new Event('userInfoChanged'));
  };

  const handleSignOut = () => {
    // Clear user info from sessionStorage (sign out - clears session)
    sessionStorage.removeItem('wewake_user_info');
    setUserInfo(null);
    // Show the user info modal again for next user
    setShowUserInfoModal(true);
    // Dispatch custom event to notify other components
    window.dispatchEvent(new Event('userInfoChanged'));
    
    console.log('User signed out - session cleared. Next user can now create workflows.');
  };

  return (
    <Router future={{ v7_relativeSplatPath: true }}>
      <div className="App">
        <Navbar onSignOut={handleSignOut} />
        
        {/* User Info Collection Modal */}
        <UserInfoModal
          isOpen={showUserInfoModal}
          onClose={() => setShowUserInfoModal(false)}
          onSubmit={handleUserInfoSubmit}
        />
        
        <Routes>
          {/* All routes are public in MVP */}
          <Route path="/" element={<HomePage />} />
          <Route path="/workflows" element={<WorkflowsDashboard />} />
          <Route path="/library" element={<LibraryDashboard />} />
          <Route path="/marketplace" element={<Marketplace />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;


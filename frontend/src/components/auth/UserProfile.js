import React, { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import Modal from '../ui/Modal';
import Button from '../ui/Button';
import { Input } from '../ui/Input';

export function UserProfile({ isOpen, onClose }) {
  const { user, updateProfile, changePassword, signOut, isLoading, error, clearError } = useAuth();
  const [activeTab, setActiveTab] = useState('profile');
  const [profileData, setProfileData] = useState({
    given_name: user?.token_payload?.given_name || '',
    family_name: user?.token_payload?.family_name || '',
    phone_number: user?.token_payload?.phone_number || '',
    address: user?.token_payload?.address || '',
    birthdate: user?.token_payload?.birthdate || ''
  });
  const [passwordData, setPasswordData] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });
  const [formErrors, setFormErrors] = useState({});
  const [successMessage, setSuccessMessage] = useState('');

  const clearMessages = () => {
    clearError();
    setSuccessMessage('');
    setFormErrors({});
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    clearMessages();

    // Filter out empty values
    const updates = {};
    Object.keys(profileData).forEach(key => {
      if (profileData[key] && profileData[key].trim()) {
        updates[key] = profileData[key].trim();
      }
    });

    if (Object.keys(updates).length === 0) {
      setFormErrors({ general: 'Please provide at least one field to update' });
      return;
    }

    const result = await updateProfile(updates);
    
    if (result.success) {
      setSuccessMessage('Profile updated successfully!');
    }
  };

  const handlePasswordSubmit = async (e) => {
    e.preventDefault();
    clearMessages();

    // Validate passwords
    const errors = {};
    if (!passwordData.currentPassword) {
      errors.currentPassword = 'Current password is required';
    }
    if (!passwordData.newPassword) {
      errors.newPassword = 'New password is required';
    } else if (passwordData.newPassword.length < 8) {
      errors.newPassword = 'Password must be at least 8 characters';
    }
    if (!passwordData.confirmPassword) {
      errors.confirmPassword = 'Please confirm your new password';
    } else if (passwordData.newPassword !== passwordData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }

    if (Object.keys(errors).length > 0) {
      setFormErrors(errors);
      return;
    }

    const result = await changePassword(passwordData.currentPassword, passwordData.newPassword);
    
    if (result.success) {
      setSuccessMessage('Password changed successfully!');
      setPasswordData({
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      });
    }
  };

  const handleInputChange = (section, field, value) => {
    if (section === 'profile') {
      setProfileData(prev => ({ ...prev, [field]: value }));
    } else if (section === 'password') {
      setPasswordData(prev => ({ ...prev, [field]: value }));
    }
    
    // Clear field error when user starts typing
    if (formErrors[field]) {
      setFormErrors(prev => ({ ...prev, [field]: '' }));
    }
    clearMessages();
  };

  const handleSignOut = async () => {
    await signOut();
    onClose();
  };

  if (!isOpen) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="User Profile" size="large">
      <div className="flex flex-col h-full">
        {/* Tab Navigation */}
        <div className="flex border-b border-gray-200 mb-6">
          <button
            onClick={() => { setActiveTab('profile'); clearMessages(); }}
            className={`px-4 py-2 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'profile'
                ? 'border-cyan-500 text-cyan-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            Profile Information
          </button>
          <button
            onClick={() => { setActiveTab('password'); clearMessages(); }}
            className={`px-4 py-2 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'password'
                ? 'border-cyan-500 text-cyan-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            Change Password
          </button>
          <button
            onClick={() => { setActiveTab('account'); clearMessages(); }}
            className={`px-4 py-2 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'account'
                ? 'border-cyan-500 text-cyan-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            Account Settings
          </button>
        </div>

        {/* Messages */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <div className="flex items-center">
              <div className="text-red-400 mr-3">⚠️</div>
              <div>
                <h3 className="text-red-800 font-medium">Error</h3>
                <p className="text-red-700 text-sm mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {successMessage && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
            <div className="flex items-center">
              <div className="text-green-400 mr-3">✅</div>
              <div>
                <h3 className="text-green-800 font-medium">Success</h3>
                <p className="text-green-700 text-sm mt-1">{successMessage}</p>
              </div>
            </div>
          </div>
        )}

        {formErrors.general && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-700 text-sm">{formErrors.general}</p>
          </div>
        )}

        {/* Tab Content */}
        <div className="flex-1">
          {activeTab === 'profile' && (
            <form onSubmit={handleProfileSubmit} className="space-y-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center mb-4">
                  <div className="text-gray-400 mr-3">👤</div>
                  <div>
                    <h3 className="text-gray-800 font-medium">Basic Information</h3>
                    <p className="text-gray-600 text-sm">Update your personal details</p>
                  </div>
                </div>
                
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <Input
                      label="First Name"
                      type="text"
                      placeholder="Enter your first name"
                      value={profileData.given_name}
                      onChange={(e) => handleInputChange('profile', 'given_name', e.target.value)}
                      error={formErrors.given_name}
                    />
                    <Input
                      label="Last Name"
                      type="text"
                      placeholder="Enter your last name"
                      value={profileData.family_name}
                      onChange={(e) => handleInputChange('profile', 'family_name', e.target.value)}
                      error={formErrors.family_name}
                    />
                  </div>

                  <Input
                    label="Phone Number"
                    type="tel"
                    placeholder="Enter your phone number"
                    value={profileData.phone_number}
                    onChange={(e) => handleInputChange('profile', 'phone_number', e.target.value)}
                    error={formErrors.phone_number}
                  />

                  <Input
                    label="Address"
                    type="text"
                    placeholder="Enter your address"
                    value={profileData.address}
                    onChange={(e) => handleInputChange('profile', 'address', e.target.value)}
                    error={formErrors.address}
                  />

                  <Input
                    label="Birth Date"
                    type="date"
                    value={profileData.birthdate}
                    onChange={(e) => handleInputChange('profile', 'birthdate', e.target.value)}
                    error={formErrors.birthdate}
                  />
                </div>
              </div>

              <div className="flex justify-between">
                <div className="text-sm text-gray-600">
                  <strong>Email:</strong> {user?.email || 'Not available'}
                </div>
                <Button
                  type="submit"
                  variant="primary"
                  disabled={isLoading}
                >
                  {isLoading ? 'Updating...' : 'Update Profile'}
                </Button>
              </div>
            </form>
          )}

          {activeTab === 'password' && (
            <form onSubmit={handlePasswordSubmit} className="space-y-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center mb-4">
                  <div className="text-gray-400 mr-3">🔒</div>
                  <div>
                    <h3 className="text-gray-800 font-medium">Change Password</h3>
                    <p className="text-gray-600 text-sm">Update your account password</p>
                  </div>
                </div>
                
                <div className="space-y-4">
                  <Input
                    label="Current Password"
                    type="password"
                    placeholder="Enter your current password"
                    value={passwordData.currentPassword}
                    onChange={(e) => handleInputChange('password', 'currentPassword', e.target.value)}
                    error={formErrors.currentPassword}
                    required
                  />

                  <Input
                    label="New Password"
                    type="password"
                    placeholder="Enter your new password"
                    value={passwordData.newPassword}
                    onChange={(e) => handleInputChange('password', 'newPassword', e.target.value)}
                    error={formErrors.newPassword}
                    required
                    hint="Password must be at least 8 characters"
                  />

                  <Input
                    label="Confirm New Password"
                    type="password"
                    placeholder="Confirm your new password"
                    value={passwordData.confirmPassword}
                    onChange={(e) => handleInputChange('password', 'confirmPassword', e.target.value)}
                    error={formErrors.confirmPassword}
                    required
                  />
                </div>
              </div>

              <div className="flex justify-end">
                <Button
                  type="submit"
                  variant="primary"
                  disabled={isLoading}
                >
                  {isLoading ? 'Changing Password...' : 'Change Password'}
                </Button>
              </div>
            </form>
          )}

          {activeTab === 'account' && (
            <div className="space-y-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center mb-4">
                  <div className="text-gray-400 mr-3">⚙️</div>
                  <div>
                    <h3 className="text-gray-800 font-medium">Account Information</h3>
                    <p className="text-gray-600 text-sm">Your account details and settings</p>
                  </div>
                </div>
                
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">User ID:</span>
                    <span className="text-gray-800 font-mono text-xs">{user?.user_id || 'Not available'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Email:</span>
                    <span className="text-gray-800">{user?.email || 'Not available'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Username:</span>
                    <span className="text-gray-800">{user?.username || 'Not available'}</span>
                  </div>
                </div>
              </div>

              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <div className="flex items-center mb-4">
                  <div className="text-red-400 mr-3">🚪</div>
                  <div>
                    <h3 className="text-red-800 font-medium">Sign Out</h3>
                    <p className="text-red-700 text-sm">Sign out of your account on this device</p>
                  </div>
                </div>
                
                <Button
                  onClick={handleSignOut}
                  variant="danger"
                  disabled={isLoading}
                >
                  {isLoading ? 'Signing Out...' : 'Sign Out'}
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </Modal>
  );
} 
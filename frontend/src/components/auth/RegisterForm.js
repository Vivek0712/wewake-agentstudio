import React, { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import Modal from '../ui/Modal';
import Button from '../ui/Button';
import { Input } from '../ui/Input';

export function RegisterForm({ isOpen, onClose, onSwitchToLogin }) {
  const { signUp, confirmSignUp, resendConfirmation, isLoading, error, clearError } = useAuth();
  const [step, setStep] = useState('register'); // 'register' or 'confirm'
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    firstName: '',
    lastName: '',
    confirmationCode: ''
  });
  const [formErrors, setFormErrors] = useState({});

  const validateRegistrationForm = () => {
    const errors = {};
    
    if (!formData.firstName) {
      errors.firstName = 'First name is required';
    }
    
    if (!formData.lastName) {
      errors.lastName = 'Last name is required';
    }
    
    if (!formData.email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Email is invalid';
    }
    
    if (!formData.password) {
      errors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      errors.password = 'Password must be at least 8 characters';
    }
    
    if (!formData.confirmPassword) {
      errors.confirmPassword = 'Please confirm your password';
    } else if (formData.password !== formData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }
    
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const validateConfirmationForm = () => {
    const errors = {};
    
    if (!formData.confirmationCode) {
      errors.confirmationCode = 'Confirmation code is required';
    } else if (formData.confirmationCode.length < 6) {
      errors.confirmationCode = 'Confirmation code must be at least 6 characters';
    }
    
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleRegisterSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateRegistrationForm()) {
      return;
    }
    
    clearError();
    
    const result = await signUp(
      formData.email,
      formData.password,
      formData.firstName,
      formData.lastName
    );
    
    if (result.success) {
      setStep('confirm');
      setFormErrors({});
    }
  };

  const handleConfirmSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateConfirmationForm()) {
      return;
    }
    
    clearError();
    
    const result = await confirmSignUp(formData.email, formData.confirmationCode);
    
    if (result.success) {
      // Registration complete, switch to login
      onSwitchToLogin();
      resetForm();
    }
  };

  const handleResendCode = async () => {
    clearError();
    const result = await resendConfirmation(formData.email);
    // The result will show a success/error message through the auth context
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    // Clear field error when user starts typing
    if (formErrors[field]) {
      setFormErrors(prev => ({ ...prev, [field]: '' }));
    }
    clearError();
  };

  const resetForm = () => {
    setFormData({
      email: '',
      password: '',
      confirmPassword: '',
      firstName: '',
      lastName: '',
      confirmationCode: ''
    });
    setFormErrors({});
    setStep('register');
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  if (!isOpen) return null;

  return (
    <Modal 
      isOpen={isOpen} 
      onClose={handleClose} 
      title={step === 'register' ? 'Create Your Account' : 'Verify Your Email'} 
      size="medium"
    >
      {step === 'register' ? (
        <form onSubmit={handleRegisterSubmit} className="space-y-6">
          {/* Global Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-center">
                <div className="text-red-400 mr-3">⚠️</div>
                <div>
                  <h3 className="text-red-800 font-medium">Registration Error</h3>
                  <p className="text-red-700 text-sm mt-1">{error}</p>
                </div>
              </div>
            </div>
          )}

          {/* Name Fields */}
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="First Name"
              type="text"
              placeholder="Enter your first name"
              value={formData.firstName}
              onChange={(e) => handleInputChange('firstName', e.target.value)}
              error={formErrors.firstName}
              required
            />
            <Input
              label="Last Name"
              type="text"
              placeholder="Enter your last name"
              value={formData.lastName}
              onChange={(e) => handleInputChange('lastName', e.target.value)}
              error={formErrors.lastName}
              required
            />
          </div>

          {/* Email Field */}
          <Input
            label="Email Address"
            type="email"
            placeholder="Enter your email"
            value={formData.email}
            onChange={(e) => handleInputChange('email', e.target.value)}
            error={formErrors.email}
            required
          />

          {/* Password Fields */}
          <Input
            label="Password"
            type="password"
            placeholder="Enter your password"
            value={formData.password}
            onChange={(e) => handleInputChange('password', e.target.value)}
            error={formErrors.password}
            required
            hint="Password must be at least 8 characters"
          />

          <Input
            label="Confirm Password"
            type="password"
            placeholder="Confirm your password"
            value={formData.confirmPassword}
            onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
            error={formErrors.confirmPassword}
            required
          />

          {/* Submit Button */}
          <Button
            type="submit"
            variant="primary"
            size="large"
            disabled={isLoading}
            className="w-full"
          >
            {isLoading ? (
              <div className="flex items-center justify-center">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Creating Account...
              </div>
            ) : (
              'Create Account'
            )}
          </Button>

          {/* Switch to Login */}
          <div className="text-center">
            <span className="text-gray-600">Already have an account? </span>
            <button
              type="button"
              onClick={onSwitchToLogin}
              className="text-cyan-600 hover:text-cyan-800 font-medium"
            >
              Sign in here
            </button>
          </div>
        </form>
      ) : (
        <form onSubmit={handleConfirmSubmit} className="space-y-6">
          {/* Global Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-center">
                <div className="text-red-400 mr-3">⚠️</div>
                <div>
                  <h3 className="text-red-800 font-medium">Verification Error</h3>
                  <p className="text-red-700 text-sm mt-1">{error}</p>
                </div>
              </div>
            </div>
          )}

          {/* Instructions */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-center">
              <div className="text-blue-400 mr-3">📧</div>
              <div>
                <h3 className="text-blue-800 font-medium">Check Your Email</h3>
                <p className="text-blue-700 text-sm mt-1">
                  We've sent a verification code to <strong>{formData.email}</strong>. 
                  Please check your email and enter the code below.
                </p>
              </div>
            </div>
          </div>

          {/* Confirmation Code Field */}
          <Input
            label="Verification Code"
            type="text"
            placeholder="Enter the 6-digit code"
            value={formData.confirmationCode}
            onChange={(e) => handleInputChange('confirmationCode', e.target.value)}
            error={formErrors.confirmationCode}
            required
            maxLength={6}
          />

          {/* Resend Code */}
          <div className="text-center">
            <button
              type="button"
              onClick={handleResendCode}
              className="text-cyan-600 hover:text-cyan-800 text-sm font-medium"
              disabled={isLoading}
            >
              Didn't receive the code? Resend it
            </button>
          </div>

          {/* Submit Button */}
          <Button
            type="submit"
            variant="primary"
            size="large"
            disabled={isLoading}
            className="w-full"
          >
            {isLoading ? (
              <div className="flex items-center justify-center">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Verifying...
              </div>
            ) : (
              'Verify Email'
            )}
          </Button>

          {/* Back to Register */}
          <div className="text-center">
            <button
              type="button"
              onClick={() => setStep('register')}
              className="text-gray-600 hover:text-gray-800 text-sm font-medium"
            >
              ← Back to registration
            </button>
          </div>
        </form>
      )}
    </Modal>
  );
} 
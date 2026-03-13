// API Base URLs
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001';

// API Endpoints
export const ENDPOINTS = {
  WORKFLOWS: '/workflows/v2',
  AUTH: {
    PROFILE: '/auth/profile',
    VALIDATE: '/auth/validate'
  },
  AGENTS: '/agents'
};

// HTTP Methods
export const HTTP_METHODS = {
  GET: 'GET',
  POST: 'POST',
  PUT: 'PUT',
  DELETE: 'DELETE',
  PATCH: 'PATCH'
};

// Response Status Codes
export const STATUS_CODES = {
  OK: 200,
  CREATED: 201,
  BAD_REQUEST: 400,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  INTERNAL_SERVER_ERROR: 500
}; 
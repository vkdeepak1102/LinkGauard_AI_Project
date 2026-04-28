/**
 * Application Configuration
 * Centralized source for all external URLs and environment-specific settings.
 */

export const config = {
  // Backend API URL
  apiUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',

  homeUrl: '/',
};

export default config;

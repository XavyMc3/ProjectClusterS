// API Configuration
// This file provides the backend API URL based on the environment

export const getApiUrl = (): string => {
    // In production, use the environment variable
    // In development, use localhost
    if (import.meta.env.PUBLIC_API_URL) {
        return import.meta.env.PUBLIC_API_URL;
    }

    // Default to localhost for development
    return 'http://localhost:8000';
};

export const API_URL = getApiUrl();

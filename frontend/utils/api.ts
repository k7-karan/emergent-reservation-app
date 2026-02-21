import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_URL } from './config';

interface RequestOptions extends RequestInit {
  requireAuth?: boolean;
}

export const apiRequest = async (endpoint: string, options: RequestOptions = {}) => {
  const { requireAuth = false, ...fetchOptions } = options;
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...fetchOptions.headers,
  };

  if (requireAuth) {
    const token = await AsyncStorage.getItem('session_token');
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...fetchOptions,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(error.detail || 'Request failed');
  }

  return response.json();
};

export const getProperties = async (filters: any = {}) => {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== '') {
      params.append(key, String(value));
    }
  });
  
  return apiRequest(`/api/properties?${params.toString()}`);
};

export const getProperty = async (propertyId: string) => {
  return apiRequest(`/api/properties/${propertyId}`);
};

export const createBooking = async (bookingData: any) => {
  return apiRequest('/api/bookings', {
    method: 'POST',
    body: JSON.stringify(bookingData),
    requireAuth: true,
  });
};

export const getBookings = async () => {
  return apiRequest('/api/bookings', { requireAuth: true });
};

export const cancelBooking = async (bookingId: string) => {
  return apiRequest(`/api/bookings/${bookingId}/cancel`, {
    method: 'PUT',
    requireAuth: true,
  });
};

export const createReview = async (reviewData: any) => {
  return apiRequest('/api/reviews', {
    method: 'POST',
    body: JSON.stringify(reviewData),
    requireAuth: true,
  });
};

export const createProperty = async (propertyData: any) => {
  return apiRequest('/api/properties', {
    method: 'POST',
    body: JSON.stringify(propertyData),
    requireAuth: true,
  });
};

export const getAdminBookings = async () => {
  return apiRequest('/api/admin/bookings', { requireAuth: true });
};

export const getAnalytics = async () => {
  return apiRequest('/api/admin/analytics', { requireAuth: true });
};

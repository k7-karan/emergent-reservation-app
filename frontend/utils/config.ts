import Constants from 'expo-constants';

export const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL || '';

// REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
export const GOOGLE_AUTH_URL = 'https://auth.emergentagent.com';

export const LOCATIONS = ['Noida', 'Greater Noida', 'Noida Extension'];

export const EVENT_TYPES = [
  { label: 'Corporate Meeting', value: 'corporate_meeting' },
  { label: 'Team Party', value: 'team_party' },
  { label: 'Client Dinner', value: 'client_dinner' },
  { label: 'Conference', value: 'conference' },
  { label: 'Celebration', value: 'celebration' },
  { label: 'Other', value: 'other' },
];

export const CUISINES = [
  'Indian',
  'Chinese',
  'Continental',
  'Italian',
  'Mexican',
  'Thai',
  'Japanese',
];

export const CAPACITY_RANGES = [
  { label: '10-30 people', min: 10, max: 30 },
  { label: '30-60 people', min: 30, max: 60 },
  { label: '60-100 people', min: 60, max: 100 },
];

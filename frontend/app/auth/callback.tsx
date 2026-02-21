import React, { useEffect, useRef } from 'react';
import { View, Text, ActivityIndicator, StyleSheet } from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { useAuth } from '../../contexts/AuthContext';
import { Platform } from 'react-native';

export default function AuthCallback() {
  const router = useRouter();
  const { login } = useAuth();
  const params = useLocalSearchParams();
  const hasProcessed = useRef(false);

  useEffect(() => {
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const processAuth = async () => {
      try {
        let sessionId: string | null = null;

        // For web, check URL hash
        if (Platform.OS === 'web') {
          const hash = window.location.hash;
          if (hash && hash.includes('session_id=')) {
            const match = hash.match(/session_id=([^&]+)/);
            if (match) {
              sessionId = match[1];
            }
          }
        }

        // For mobile or query params
        if (!sessionId && params.session_id) {
          sessionId = params.session_id as string;
        }

        if (!sessionId) {
          console.error('No session ID found');
          router.replace('/auth/login');
          return;
        }

        // Exchange session_id for user data
        await login(sessionId);

        // Clear hash and redirect
        if (Platform.OS === 'web') {
          window.history.replaceState({}, document.title, window.location.pathname);
        }

        router.replace('/(tabs)/home');
      } catch (error) {
        console.error('Auth callback error:', error);
        router.replace('/auth/login');
      }
    };

    processAuth();
  }, []);

  return (
    <View style={styles.container}>
      <ActivityIndicator size="large" color="#007AFF" />
      <Text style={styles.text}>Completing sign in...</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
  },
  text: {
    marginTop: 16,
    fontSize: 16,
    color: '#666',
  },
});

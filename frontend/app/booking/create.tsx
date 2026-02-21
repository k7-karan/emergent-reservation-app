import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  TextInput,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { createBooking } from '../../utils/api';
import { EVENT_TYPES } from '../../utils/config';
import { format, addDays } from 'date-fns';

export default function CreateBookingScreen() {
  const router = useRouter();
  const params = useLocalSearchParams();
  
  const propertyId = params.propertyId as string;
  const propertyName = params.propertyName as string;
  const pricePerPerson = parseFloat(params.pricePerPerson as string) || 500;

  const [date, setDate] = useState(format(addDays(new Date(), 1), 'yyyy-MM-dd'));
  const [time, setTime] = useState('18:00');
  const [pax, setPax] = useState('20');
  const [eventType, setEventType] = useState('corporate_meeting');
  const [specialInstructions, setSpecialInstructions] = useState('');
  const [showEventPicker, setShowEventPicker] = useState(false);
  const [loading, setLoading] = useState(false);

  const calculateTotal = () => {
    const guests = parseInt(pax) || 0;
    const subtotal = guests * pricePerPerson;
    return Math.max(subtotal, 5000); // Minimum booking amount
  };

  const handleCreateBooking = async () => {
    // Validation
    const guests = parseInt(pax);
    if (!guests || guests < 10 || guests > 100) {
      Alert.alert('Invalid Input', 'Please enter number of guests between 10 and 100');
      return;
    }

    if (!date || !time) {
      Alert.alert('Invalid Input', 'Please select date and time');
      return;
    }

    setLoading(true);

    try {
      const booking = await createBooking({
        property_id: propertyId,
        date,
        time,
        pax: guests,
        event_type: eventType,
        special_instructions: specialInstructions || undefined,
      });

      // In a real app, you'd integrate with Razorpay here
      // For now, we'll just show confirmation
      router.push({
        pathname: '/booking/confirmation',
        params: {
          bookingId: booking.booking_id,
          propertyName,
          date,
          time,
          pax: guests.toString(),
          amount: calculateTotal().toString(),
        },
      });
    } catch (error: any) {
      Alert.alert('Booking Failed', error.message || 'Could not create booking');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardView}
      >
        {/* Header */}
        <View style={styles.header}>
          <TouchableOpacity
            style={styles.backButton}
            onPress={() => router.back()}
          >
            <Ionicons name="arrow-back" size={24} color="#1A1A1A" />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Create Booking</Text>
          <View style={{ width: 40 }} />
        </View>

        <ScrollView
          style={styles.scrollView}
          contentContainerStyle={styles.scrollContent}
          showsVerticalScrollIndicator={false}
        >
          {/* Property Name */}
          <View style={styles.card}>
            <Text style={styles.propertyName}>{propertyName}</Text>
          </View>

          {/* Date */}
          <View style={styles.inputSection}>
            <Text style={styles.label}>Date</Text>
            <View style={styles.inputContainer}>
              <Ionicons name="calendar" size={20} color="#666" />
              <TextInput
                style={styles.input}
                value={date}
                onChangeText={setDate}
                placeholder="YYYY-MM-DD"
                placeholderTextColor="#999"
              />
            </View>
            <Text style={styles.hint}>
              Format: YYYY-MM-DD (e.g., {format(new Date(), 'yyyy-MM-dd')})
            </Text>
          </View>

          {/* Time */}
          <View style={styles.inputSection}>
            <Text style={styles.label}>Time</Text>
            <View style={styles.inputContainer}>
              <Ionicons name="time" size={20} color="#666" />
              <TextInput
                style={styles.input}
                value={time}
                onChangeText={setTime}
                placeholder="HH:MM"
                placeholderTextColor="#999"
              />
            </View>
            <Text style={styles.hint}>24-hour format (e.g., 18:00 for 6 PM)</Text>
          </View>

          {/* Number of Guests */}
          <View style={styles.inputSection}>
            <Text style={styles.label}>Number of Guests</Text>
            <View style={styles.inputContainer}>
              <Ionicons name="people" size={20} color="#666" />
              <TextInput
                style={styles.input}
                value={pax}
                onChangeText={setPax}
                placeholder="Enter number of guests"
                placeholderTextColor="#999"
                keyboardType="number-pad"
              />
            </View>
            <Text style={styles.hint}>Minimum 10, Maximum 100 guests</Text>
          </View>

          {/* Event Type */}
          <View style={styles.inputSection}>
            <Text style={styles.label}>Event Type</Text>
            <TouchableOpacity
              style={styles.inputContainer}
              onPress={() => setShowEventPicker(!showEventPicker)}
            >
              <Ionicons name="briefcase" size={20} color="#666" />
              <Text style={styles.pickerText}>
                {EVENT_TYPES.find(e => e.value === eventType)?.label || 'Select event type'}
              </Text>
              <Ionicons name="chevron-down" size={20} color="#666" />
            </TouchableOpacity>
            {showEventPicker && (
              <View style={styles.pickerContainer}>
                {EVENT_TYPES.map((type) => (
                  <TouchableOpacity
                    key={type.value}
                    style={styles.pickerOption}
                    onPress={() => {
                      setEventType(type.value);
                      setShowEventPicker(false);
                    }}
                  >
                    <Text
                      style={[
                        styles.pickerOptionText,
                        eventType === type.value && styles.pickerOptionTextActive,
                      ]}
                    >
                      {type.label}
                    </Text>
                    {eventType === type.value && (
                      <Ionicons name="checkmark" size={20} color="#007AFF" />
                    )}
                  </TouchableOpacity>
                ))}
              </View>
            )}
          </View>

          {/* Special Instructions */}
          <View style={styles.inputSection}>
            <Text style={styles.label}>Special Instructions (Optional)</Text>
            <TextInput
              style={[styles.inputContainer, styles.textArea]}
              value={specialInstructions}
              onChangeText={setSpecialInstructions}
              placeholder="Any special requirements or notes..."
              placeholderTextColor="#999"
              multiline
              numberOfLines={4}
              textAlignVertical="top"
            />
          </View>

          {/* Booking Summary */}
          <View style={styles.summaryCard}>
            <Text style={styles.summaryTitle}>Booking Summary</Text>
            
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Guests</Text>
              <Text style={styles.summaryValue}>{pax || '0'}</Text>
            </View>

            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Price per person</Text>
              <Text style={styles.summaryValue}>₹{pricePerPerson}</Text>
            </View>

            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Subtotal</Text>
              <Text style={styles.summaryValue}>
                ₹{((parseInt(pax) || 0) * pricePerPerson).toLocaleString()}
              </Text>
            </View>

            <View style={styles.divider} />

            <View style={styles.summaryRow}>
              <Text style={styles.totalLabel}>Total Amount</Text>
              <Text style={styles.totalValue}>₹{calculateTotal().toLocaleString()}</Text>
            </View>

            <Text style={styles.note}>
              * Minimum booking amount is ₹5,000
            </Text>
          </View>

          {/* Cancellation Policy */}
          <View style={styles.policyCard}>
            <View style={styles.policyHeader}>
              <Ionicons name="information-circle" size={20} color="#007AFF" />
              <Text style={styles.policyTitle}>Cancellation Policy</Text>
            </View>
            <Text style={styles.policyText}>
              • Free cancellation up to 10 days before the event
            </Text>
            <Text style={styles.policyText}>
              • No refund for cancellations within 10 days
            </Text>
          </View>
        </ScrollView>

        {/* Proceed Button */}
        <View style={styles.footer}>
          <TouchableOpacity
            style={[styles.proceedButton, loading && styles.proceedButtonDisabled]}
            onPress={handleCreateBooking}
            disabled={loading}
            activeOpacity={0.8}
          >
            <Text style={styles.proceedButtonText}>
              {loading ? 'Processing...' : 'Proceed to Payment'}
            </Text>
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F9FA',
  },
  keyboardView: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E5EA',
  },
  backButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
  },
  card: {
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    marginBottom: 16,
  },
  propertyName: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1A1A1A',
  },
  inputSection: {
    marginBottom: 20,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1A1A1A',
    marginBottom: 8,
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    borderRadius: 12,
    paddingHorizontal: 16,
    paddingVertical: 14,
    gap: 12,
  },
  input: {
    flex: 1,
    fontSize: 16,
    color: '#1A1A1A',
  },
  hint: {
    fontSize: 12,
    color: '#999',
    marginTop: 6,
    marginLeft: 4,
  },
  pickerText: {
    flex: 1,
    fontSize: 16,
    color: '#1A1A1A',
  },
  pickerContainer: {
    backgroundColor: '#fff',
    borderRadius: 12,
    marginTop: 8,
    overflow: 'hidden',
  },
  pickerOption: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 14,
    borderBottomWidth: 1,
    borderBottomColor: '#F0F0F0',
  },
  pickerOptionText: {
    fontSize: 16,
    color: '#666',
  },
  pickerOptionTextActive: {
    color: '#007AFF',
    fontWeight: '600',
  },
  textArea: {
    minHeight: 100,
    paddingTop: 14,
    alignItems: 'flex-start',
  },
  summaryCard: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 12,
    marginBottom: 16,
  },
  summaryTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1A1A1A',
    marginBottom: 16,
  },
  summaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  summaryLabel: {
    fontSize: 14,
    color: '#666',
  },
  summaryValue: {
    fontSize: 14,
    fontWeight: '500',
    color: '#1A1A1A',
  },
  divider: {
    height: 1,
    backgroundColor: '#E5E5EA',
    marginVertical: 12,
  },
  totalLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  totalValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#007AFF',
  },
  note: {
    fontSize: 12,
    color: '#999',
    marginTop: 12,
    fontStyle: 'italic',
  },
  policyCard: {
    backgroundColor: '#E3F2FD',
    padding: 16,
    borderRadius: 12,
    marginBottom: 20,
  },
  policyHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 12,
  },
  policyTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  policyText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 6,
  },
  footer: {
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#E5E5EA',
    paddingHorizontal: 20,
    paddingVertical: 12,
  },
  proceedButton: {
    backgroundColor: '#007AFF',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  proceedButtonDisabled: {
    opacity: 0.6,
  },
  proceedButtonText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
  },
});

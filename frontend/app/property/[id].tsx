import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
  ActivityIndicator,
  Dimensions,
  Alert,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { getProperty } from '../../utils/api';

const { width } = Dimensions.get('window');

interface Property {
  property_id: string;
  name: string;
  property_type: string;
  location: string;
  address: string;
  images: string[];
  description: string;
  ambience: string;
  min_capacity: number;
  max_capacity: number;
  amenities: Array<{ name: string; available: boolean }>;
  cuisine: string[];
  veg_non_veg: string;
  parking_available: boolean;
  price_per_person: number;
  rating: number;
  reviews: Array<{
    user_name: string;
    rating: number;
    comment: string;
    created_at: string;
  }>;
  menu_image?: string;
  latitude?: number;
  longitude?: number;
}

export default function PropertyDetailScreen() {
  const router = useRouter();
  const params = useLocalSearchParams();
  const [property, setProperty] = useState<Property | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentImageIndex, setCurrentImageIndex] = useState(0);

  useEffect(() => {
    loadProperty();
  }, []);

  const loadProperty = async () => {
    try {
      const propertyId = params.id as string;
      const data = await getProperty(propertyId);
      setProperty(data);
    } catch (error) {
      console.error('Error loading property:', error);
      Alert.alert('Error', 'Failed to load property details');
    } finally {
      setLoading(false);
    }
  };

  const handleReserve = () => {
    if (property) {
      router.push({
        pathname: '/booking/create',
        params: {
          propertyId: property.property_id,
          propertyName: property.name,
          pricePerPerson: property.price_per_person.toString(),
        },
      });
    }
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  if (!property) {
    return (
      <View style={styles.centerContainer}>
        <Text style={styles.errorText}>Property not found</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Header */}
      <SafeAreaView style={styles.header} edges={['top']}>
        <TouchableOpacity
          style={styles.backButton}
          onPress={() => router.back()}
        >
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </TouchableOpacity>
      </SafeAreaView>

      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {/* Image Carousel */}
        <View style={styles.imageCarousel}>
          {property.images && property.images.length > 0 ? (
            <>
              <Image
                source={{ uri: property.images[currentImageIndex] }}
                style={styles.carouselImage}
              />
              {property.images.length > 1 && (
                <View style={styles.imageIndicators}>
                  {property.images.map((_, index) => (
                    <View
                      key={index}
                      style={[
                        styles.indicator,
                        index === currentImageIndex && styles.indicatorActive,
                      ]}
                    />
                  ))}
                </View>
              )}
            </>
          ) : (
            <View style={[styles.carouselImage, styles.placeholderImage]}>
              <Ionicons name="restaurant" size={64} color="#ccc" />
            </View>
          )}
        </View>

        {/* Main Content */}
        <View style={styles.content}>
          {/* Title & Rating */}
          <View style={styles.titleSection}>
            <Text style={styles.propertyName}>{property.name}</Text>
            <View style={styles.ratingBadge}>
              <Ionicons name="star" size={18} color="#FFD700" />
              <Text style={styles.ratingText}>{property.rating.toFixed(1)}</Text>
            </View>
          </View>

          {/* Location */}
          <View style={styles.infoRow}>
            <Ionicons name="location" size={20} color="#666" />
            <Text style={styles.infoText}>{property.location}</Text>
          </View>
          <Text style={styles.address}>{property.address}</Text>

          {/* Quick Info */}
          <View style={styles.quickInfo}>
            <View style={styles.quickInfoItem}>
              <Ionicons name="people" size={24} color="#007AFF" />
              <Text style={styles.quickInfoText}>
                {property.min_capacity}-{property.max_capacity}
              </Text>
              <Text style={styles.quickInfoLabel}>Capacity</Text>
            </View>
            <View style={styles.quickInfoItem}>
              <Ionicons name="restaurant" size={24} color="#007AFF" />
              <Text style={styles.quickInfoText}>
                {property.veg_non_veg === 'veg'
                  ? 'Veg'
                  : property.veg_non_veg === 'non_veg'
                  ? 'Non-Veg'
                  : 'Both'}
              </Text>
              <Text style={styles.quickInfoLabel}>Food</Text>
            </View>
            <View style={styles.quickInfoItem}>
              <Ionicons
                name={property.parking_available ? 'car' : 'close-circle'}
                size={24}
                color={property.parking_available ? '#007AFF' : '#999'}
              />
              <Text style={styles.quickInfoText}>
                {property.parking_available ? 'Yes' : 'No'}
              </Text>
              <Text style={styles.quickInfoLabel}>Parking</Text>
            </View>
          </View>

          {/* Description */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Description</Text>
            <Text style={styles.description}>{property.description}</Text>
          </View>

          {/* Ambience */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Ambience</Text>
            <Text style={styles.description}>{property.ambience}</Text>
          </View>

          {/* Amenities */}
          {property.amenities && property.amenities.length > 0 && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Amenities</Text>
              <View style={styles.amenitiesGrid}>
                {property.amenities.map((amenity, index) => (
                  <View key={index} style={styles.amenityItem}>
                    <Ionicons
                      name={amenity.available ? 'checkmark-circle' : 'close-circle'}
                      size={20}
                      color={amenity.available ? '#4CAF50' : '#999'}
                    />
                    <Text
                      style={[
                        styles.amenityText,
                        !amenity.available && styles.amenityTextDisabled,
                      ]}
                    >
                      {amenity.name}
                    </Text>
                  </View>
                ))}
              </View>
            </View>
          )}

          {/* Cuisine */}
          {property.cuisine && property.cuisine.length > 0 && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Cuisine</Text>
              <View style={styles.cuisineContainer}>
                {property.cuisine.map((item, index) => (
                  <View key={index} style={styles.cuisineChip}>
                    <Text style={styles.cuisineText}>{item}</Text>
                  </View>
                ))}
              </View>
            </View>
          )}

          {/* Reviews */}
          {property.reviews && property.reviews.length > 0 && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>
                Reviews ({property.reviews.length})
              </Text>
              {property.reviews.slice(0, 3).map((review, index) => (
                <View key={index} style={styles.reviewItem}>
                  <View style={styles.reviewHeader}>
                    <Text style={styles.reviewerName}>{review.user_name}</Text>
                    <View style={styles.reviewRating}>
                      <Ionicons name="star" size={14} color="#FFD700" />
                      <Text style={styles.reviewRatingText}>
                        {review.rating.toFixed(1)}
                      </Text>
                    </View>
                  </View>
                  <Text style={styles.reviewComment}>{review.comment}</Text>
                </View>
              ))}
            </View>
          )}

          {/* Pricing */}
          <View style={styles.pricingCard}>
            <Text style={styles.pricingLabel}>Starting from</Text>
            <View style={styles.pricingRow}>
              <Text style={styles.price}>₹{property.price_per_person}</Text>
              <Text style={styles.priceUnit}>/person</Text>
            </View>
            <Text style={styles.pricingNote}>
              Minimum booking amount: ₹5,000
            </Text>
          </View>
        </View>
      </ScrollView>

      {/* Reserve Button */}
      <SafeAreaView style={styles.footer} edges={['bottom']}>
        <TouchableOpacity
          style={styles.reserveButton}
          onPress={handleReserve}
          activeOpacity={0.8}
        >
          <Text style={styles.reserveButtonText}>Reserve Now</Text>
        </TouchableOpacity>
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorText: {
    fontSize: 16,
    color: '#666',
  },
  header: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    zIndex: 10,
    paddingHorizontal: 16,
  },
  backButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  scrollView: {
    flex: 1,
  },
  imageCarousel: {
    width: width,
    height: 300,
    position: 'relative',
  },
  carouselImage: {
    width: width,
    height: 300,
  },
  placeholderImage: {
    backgroundColor: '#f0f0f0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  imageIndicators: {
    position: 'absolute',
    bottom: 16,
    left: 0,
    right: 0,
    flexDirection: 'row',
    justifyContent: 'center',
    gap: 6,
  },
  indicator: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: 'rgba(255, 255, 255, 0.5)',
  },
  indicatorActive: {
    backgroundColor: '#fff',
    width: 24,
  },
  content: {
    padding: 20,
  },
  titleSection: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  propertyName: {
    flex: 1,
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1A1A1A',
    marginRight: 12,
  },
  ratingBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#FFF9E6',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    gap: 4,
  },
  ratingText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 4,
  },
  infoText: {
    fontSize: 16,
    color: '#666',
  },
  address: {
    fontSize: 14,
    color: '#999',
    marginLeft: 28,
    marginBottom: 20,
  },
  quickInfo: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    backgroundColor: '#F8F9FA',
    borderRadius: 12,
    padding: 20,
    marginBottom: 24,
  },
  quickInfoItem: {
    alignItems: 'center',
  },
  quickInfoText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1A1A1A',
    marginTop: 8,
  },
  quickInfoLabel: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1A1A1A',
    marginBottom: 12,
  },
  description: {
    fontSize: 15,
    color: '#666',
    lineHeight: 22,
  },
  amenitiesGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  amenityItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    width: '47%',
  },
  amenityText: {
    fontSize: 14,
    color: '#1A1A1A',
  },
  amenityTextDisabled: {
    color: '#999',
  },
  cuisineContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  cuisineChip: {
    backgroundColor: '#E3F2FD',
    paddingHorizontal: 14,
    paddingVertical: 8,
    borderRadius: 20,
  },
  cuisineText: {
    fontSize: 14,
    color: '#007AFF',
    fontWeight: '500',
  },
  reviewItem: {
    backgroundColor: '#F8F9FA',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  reviewHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  reviewerName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  reviewRating: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  reviewRatingText: {
    fontSize: 14,
    color: '#666',
  },
  reviewComment: {
    fontSize: 14,
    color: '#666',
    lineHeight: 20,
  },
  pricingCard: {
    backgroundColor: '#E3F2FD',
    padding: 20,
    borderRadius: 12,
    marginBottom: 20,
  },
  pricingLabel: {
    fontSize: 14,
    color: '#666',
    marginBottom: 4,
  },
  pricingRow: {
    flexDirection: 'row',
    alignItems: 'baseline',
    marginBottom: 8,
  },
  price: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#007AFF',
  },
  priceUnit: {
    fontSize: 16,
    color: '#666',
    marginLeft: 4,
  },
  pricingNote: {
    fontSize: 12,
    color: '#666',
  },
  footer: {
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#E5E5EA',
    paddingHorizontal: 20,
    paddingVertical: 12,
  },
  reserveButton: {
    backgroundColor: '#007AFF',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  reserveButtonText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
  },
});

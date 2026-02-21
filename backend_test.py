#!/usr/bin/env python3
import requests
import json
import uuid
from datetime import datetime, timedelta
import os

# Backend URL from environment
BACKEND_URL = "https://table-reserve-68.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.user_session_token = None
        self.admin_session_token = None
        self.user_id = None
        self.admin_id = None
        self.test_results = {}

    def log_test(self, test_name, success, message="", response_data=None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if not success and response_data:
            print(f"   Response: {response_data}")
        self.test_results[test_name] = {"success": success, "message": message}

    def load_test_tokens(self):
        """Load test tokens from /tmp/test_tokens.txt file"""
        print("\n=== Loading Test Tokens ===")
        
        try:
            with open('/tmp/test_tokens.txt', 'r') as f:
                lines = f.read().strip().split('\n')
                
            for line in lines:
                if '=' in line:
                    key, value = line.split('=', 1)
                    if key == 'REGULAR_TOKEN':
                        self.user_session_token = value
                    elif key == 'ADMIN_TOKEN':
                        self.admin_session_token = value
                    elif key == 'USER_ID':
                        self.user_id = value
                    elif key == 'ADMIN_ID':
                        self.admin_id = value
            
            if self.user_session_token and self.admin_session_token:
                print(f"✅ Test tokens loaded successfully")
                print(f"User token: {self.user_session_token[:20]}...")
                print(f"Admin token: {self.admin_session_token[:20]}...")
                return True
            else:
                print("❌ Failed to load required tokens")
                return False
                
        except Exception as e:
            print(f"❌ Failed to load test tokens: {e}")
            return False

    def test_public_properties_endpoints(self):
        """Test public property endpoints (no auth required)"""
        print("\n=== Testing Public Property Endpoints ===")
        
        # Test 1: Get all properties
        try:
            response = requests.get(f"{BACKEND_URL}/properties")
            if response.status_code == 200:
                properties = response.json()
                self.log_test("GET /api/properties", True, f"Retrieved {len(properties)} properties")
            else:
                self.log_test("GET /api/properties", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties", False, f"Request failed: {e}")

        # Test 2: Get properties with location filter
        try:
            response = requests.get(f"{BACKEND_URL}/properties?location=Noida")
            if response.status_code == 200:
                properties = response.json()
                self.log_test("GET /api/properties?location=Noida", True, f"Retrieved {len(properties)} properties in Noida")
            else:
                self.log_test("GET /api/properties?location=Noida", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties?location=Noida", False, f"Request failed: {e}")

        # Test 3: Get properties with type filter
        try:
            response = requests.get(f"{BACKEND_URL}/properties?property_type=restaurant")
            if response.status_code == 200:
                properties = response.json()
                self.log_test("GET /api/properties?property_type=restaurant", True, f"Retrieved {len(properties)} restaurants")
            else:
                self.log_test("GET /api/properties?property_type=restaurant", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties?property_type=restaurant", False, f"Request failed: {e}")

        # Test 4: Get properties with veg_non_veg filter
        try:
            response = requests.get(f"{BACKEND_URL}/properties?veg_non_veg=veg")
            if response.status_code == 200:
                properties = response.json()
                self.log_test("GET /api/properties?veg_non_veg=veg", True, f"Retrieved {len(properties)} veg properties")
            else:
                self.log_test("GET /api/properties?veg_non_veg=veg", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties?veg_non_veg=veg", False, f"Request failed: {e}")

        # Test 5: Get properties with parking filter
        try:
            response = requests.get(f"{BACKEND_URL}/properties?parking=true")
            if response.status_code == 200:
                properties = response.json()
                self.log_test("GET /api/properties?parking=true", True, f"Retrieved {len(properties)} properties with parking")
            else:
                self.log_test("GET /api/properties?parking=true", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties?parking=true", False, f"Request failed: {e}")

        # Test 6: Get specific property details (using prop_001)
        try:
            # Test with prop_001 as mentioned in requirements
            response = requests.get(f"{BACKEND_URL}/properties/prop_001")
            if response.status_code == 200:
                property_data = response.json()
                self.log_test("GET /api/properties/prop_001", True, f"Retrieved property: {property_data.get('name', 'Unknown')}")
            elif response.status_code == 404:
                # If prop_001 doesn't exist, try with first available property
                response = requests.get(f"{BACKEND_URL}/properties")
                if response.status_code == 200 and response.json():
                    property_id = response.json()[0]["property_id"]
                    
                    # Test getting specific property
                    response = requests.get(f"{BACKEND_URL}/properties/{property_id}")
                    if response.status_code == 200:
                        property_data = response.json()
                        self.log_test(f"GET /api/properties/{property_id}", True, f"Retrieved property: {property_data.get('name', 'Unknown')}")
                    else:
                        self.log_test(f"GET /api/properties/{property_id}", False, f"Status: {response.status_code}", response.text)
                else:
                    self.log_test("GET /api/properties/{property_id}", False, "No properties available to test with")
            else:
                self.log_test("GET /api/properties/prop_001", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/properties/prop_001", False, f"Request failed: {e}")

        # Test 7: Get non-existent property (should return 404)
        try:
            response = requests.get(f"{BACKEND_URL}/properties/non_existent_prop")
            if response.status_code == 404:
                self.log_test("GET /api/properties/non_existent_prop", True, "Correctly returned 404 for non-existent property")
            else:
                self.log_test("GET /api/properties/non_existent_prop", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("GET /api/properties/non_existent_prop", False, f"Request failed: {e}")

    def test_auth_endpoints(self):
        """Test authentication endpoints"""
        print("\n=== Testing Authentication Endpoints ===")
        
        if not self.user_session_token:
            print("❌ No user session token available")
            return

        # Test 1: Get current user (authenticated)
        try:
            headers = {"Authorization": f"Bearer {self.user_session_token}"}
            response = requests.get(f"{BACKEND_URL}/auth/me", headers=headers)
            if response.status_code == 200:
                user_data = response.json()
                self.log_test("GET /api/auth/me (regular user)", True, f"Retrieved user: {user_data.get('name', 'Unknown')}")
            else:
                self.log_test("GET /api/auth/me (regular user)", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/auth/me (regular user)", False, f"Request failed: {e}")
        
        # Test 1.5: Get admin user info (should have role='admin')
        if self.admin_session_token:
            try:
                admin_headers = {"Authorization": f"Bearer {self.admin_session_token}"}
                response = requests.get(f"{BACKEND_URL}/auth/me", headers=admin_headers)
                if response.status_code == 200:
                    admin_data = response.json()
                    if admin_data.get('role') == 'admin':
                        self.log_test("GET /api/auth/me (admin user)", True, f"Retrieved admin: {admin_data.get('name', 'Unknown')} with role=admin")
                    else:
                        self.log_test("GET /api/auth/me (admin user)", False, f"Admin user doesn't have admin role: {admin_data.get('role')}")
                else:
                    self.log_test("GET /api/auth/me (admin user)", False, f"Status: {response.status_code}", response.text)
            except Exception as e:
                self.log_test("GET /api/auth/me (admin user)", False, f"Request failed: {e}")

        # Test 2: Get current user without auth (should fail)
        try:
            response = requests.get(f"{BACKEND_URL}/auth/me")
            if response.status_code == 401:
                self.log_test("GET /api/auth/me (no auth)", True, "Correctly returned 401 for unauthenticated request")
            else:
                self.log_test("GET /api/auth/me (no auth)", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("GET /api/auth/me (no auth)", False, f"Request failed: {e}")

        # Test 3: Logout
        try:
            headers = {"Authorization": f"Bearer {self.user_session_token}"}
            response = requests.post(f"{BACKEND_URL}/auth/logout", headers=headers)
            if response.status_code == 200:
                self.log_test("POST /api/auth/logout", True, "User logged out successfully")
            else:
                self.log_test("POST /api/auth/logout", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("POST /api/auth/logout", False, f"Request failed: {e}")

    def test_booking_endpoints(self):
        """Test booking management endpoints"""
        print("\n=== Testing Booking Endpoints ===")
        
        if not self.user_session_token:
            print("❌ No user session token available")
            return

        headers = {"Authorization": f"Bearer {self.user_session_token}"}
        
        # First get a property to book
        try:
            response = requests.get(f"{BACKEND_URL}/properties")
            if response.status_code != 200 or not response.json():
                print("❌ No properties available for booking tests")
                return
            property_id = response.json()[0]["property_id"]
        except Exception as e:
            print(f"❌ Failed to get properties: {e}")
            return

        # Test 1: Create booking with specified test data
        booking_data = {
            "property_id": property_id,  # Will use first available property or prop_001 if it exists
            "date": "2026-03-15",
            "time": "18:00", 
            "pax": 50,
            "event_type": "corporate_meeting",
            "special_instructions": "Need projector setup"
        }
        
        booking_id = None
        try:
            response = requests.post(f"{BACKEND_URL}/bookings", headers=headers, json=booking_data)
            if response.status_code == 200:
                booking = response.json()
                booking_id = booking.get("booking_id")
                self.log_test("POST /api/bookings", True, f"Created booking: {booking_id}")
            else:
                self.log_test("POST /api/bookings", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("POST /api/bookings", False, f"Request failed: {e}")

        # Test 2: Get user bookings
        try:
            response = requests.get(f"{BACKEND_URL}/bookings", headers=headers)
            if response.status_code == 200:
                bookings = response.json()
                self.log_test("GET /api/bookings", True, f"Retrieved {len(bookings)} bookings")
            else:
                self.log_test("GET /api/bookings", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/bookings", False, f"Request failed: {e}")

        # Test 3: Get specific booking
        if booking_id:
            try:
                response = requests.get(f"{BACKEND_URL}/bookings/{booking_id}", headers=headers)
                if response.status_code == 200:
                    booking = response.json()
                    self.log_test(f"GET /api/bookings/{booking_id}", True, f"Retrieved booking for {booking.get('pax')} pax")
                else:
                    self.log_test(f"GET /api/bookings/{booking_id}", False, f"Status: {response.status_code}", response.text)
            except Exception as e:
                self.log_test(f"GET /api/bookings/{booking_id}", False, f"Request failed: {e}")

        # Test 4: Cancel booking (should work - 15 days in future)
        if booking_id:
            try:
                response = requests.put(f"{BACKEND_URL}/bookings/{booking_id}/cancel", headers=headers)
                if response.status_code == 200:
                    self.log_test(f"PUT /api/bookings/{booking_id}/cancel", True, "Booking cancelled successfully")
                else:
                    self.log_test(f"PUT /api/bookings/{booking_id}/cancel", False, f"Status: {response.status_code}", response.text)
            except Exception as e:
                self.log_test(f"PUT /api/bookings/{booking_id}/cancel", False, f"Request failed: {e}")

        # Test 5: Try to cancel booking within 10 days (should fail)
        near_booking_data = {
            "property_id": property_id,
            "date": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),  # 5 days from now
            "time": "19:00",
            "pax": 8,
            "event_type": "celebration",
            "special_instructions": "Test near-date booking"
        }
        
        try:
            response = requests.post(f"{BACKEND_URL}/bookings", headers=headers, json=near_booking_data)
            if response.status_code == 200:
                near_booking = response.json()
                near_booking_id = near_booking.get("booking_id")
                
                # Try to cancel it
                response = requests.put(f"{BACKEND_URL}/bookings/{near_booking_id}/cancel", headers=headers)
                if response.status_code == 400:
                    self.log_test("PUT /api/bookings/{booking_id}/cancel (within 10 days)", True, "Correctly prevented cancellation within 10 days")
                else:
                    self.log_test("PUT /api/bookings/{booking_id}/cancel (within 10 days)", False, f"Expected 400, got {response.status_code}")
            else:
                self.log_test("POST /api/bookings (near date)", False, f"Failed to create near-date booking: {response.status_code}")
        except Exception as e:
            self.log_test("Cancel booking within 10 days test", False, f"Request failed: {e}")

        # Test 6: Get booking without auth (should fail)
        try:
            response = requests.get(f"{BACKEND_URL}/bookings")
            if response.status_code == 401:
                self.log_test("GET /api/bookings (no auth)", True, "Correctly returned 401 for unauthenticated request")
            else:
                self.log_test("GET /api/bookings (no auth)", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("GET /api/bookings (no auth)", False, f"Request failed: {e}")

    def test_review_endpoints(self):
        """Test review endpoints"""
        print("\n=== Testing Review Endpoints ===")
        
        if not self.user_session_token:
            print("❌ No user session token available")
            return

        headers = {"Authorization": f"Bearer {self.user_session_token}"}
        
        # Get a property to review
        try:
            response = requests.get(f"{BACKEND_URL}/properties")
            if response.status_code != 200 or not response.json():
                print("❌ No properties available for review tests")
                return
            property_id = response.json()[0]["property_id"]
        except Exception as e:
            print(f"❌ Failed to get properties: {e}")
            return

        # Test 1: Create review with specified test data  
        review_data = {
            "property_id": property_id,  # Will use first available property or prop_001 if it exists
            "rating": 4.5,
            "comment": "Great venue for corporate events!"
        }
        
        try:
            response = requests.post(f"{BACKEND_URL}/reviews", headers=headers, json=review_data)
            if response.status_code == 200:
                review = response.json()
                self.log_test("POST /api/reviews", True, f"Created review with rating {review.get('rating')}")
                
                # Test that property rating got updated
                try:
                    prop_response = requests.get(f"{BACKEND_URL}/properties/{property_id}")
                    if prop_response.status_code == 200:
                        updated_property = prop_response.json()
                        updated_rating = updated_property.get('rating', 0)
                        if updated_rating > 0:
                            self.log_test("Property rating updated after review", True, f"Property rating updated to {updated_rating}")
                        else:
                            self.log_test("Property rating updated after review", False, "Property rating not updated")
                    else:
                        self.log_test("Property rating updated after review", False, "Could not retrieve property to check rating")
                except Exception as e:
                    self.log_test("Property rating updated after review", False, f"Failed to check property rating: {e}")
            else:
                self.log_test("POST /api/reviews", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("POST /api/reviews", False, f"Request failed: {e}")

        # Test 2: Create review without auth (should fail)
        try:
            response = requests.post(f"{BACKEND_URL}/reviews", json=review_data)
            if response.status_code == 401:
                self.log_test("POST /api/reviews (no auth)", True, "Correctly returned 401 for unauthenticated request")
            else:
                self.log_test("POST /api/reviews (no auth)", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("POST /api/reviews (no auth)", False, f"Request failed: {e}")

        # Test 3: Create review for non-existent property (should fail)
        invalid_review_data = {
            "property_id": "non_existent_prop",
            "rating": 3.0,
            "comment": "This should fail"
        }
        
        try:
            response = requests.post(f"{BACKEND_URL}/reviews", headers=headers, json=invalid_review_data)
            if response.status_code == 404:
                self.log_test("POST /api/reviews (invalid property)", True, "Correctly returned 404 for non-existent property")
            else:
                self.log_test("POST /api/reviews (invalid property)", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("POST /api/reviews (invalid property)", False, f"Request failed: {e}")

    def test_admin_endpoints(self):
        """Test admin-only endpoints"""
        print("\n=== Testing Admin Endpoints ===")
        
        if not self.admin_session_token:
            print("❌ No admin session token available")
            return

        admin_headers = {"Authorization": f"Bearer {self.admin_session_token}"}
        user_headers = {"Authorization": f"Bearer {self.user_session_token}"}
        
        # Test 1: Get all bookings (admin only)
        try:
            response = requests.get(f"{BACKEND_URL}/admin/bookings", headers=admin_headers)
            if response.status_code == 200:
                bookings = response.json()
                self.log_test("GET /api/admin/bookings", True, f"Admin retrieved {len(bookings)} bookings")
            else:
                self.log_test("GET /api/admin/bookings", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/admin/bookings", False, f"Request failed: {e}")

        # Test 2: Get analytics (admin only)
        try:
            response = requests.get(f"{BACKEND_URL}/admin/analytics", headers=admin_headers)
            if response.status_code == 200:
                analytics = response.json()
                self.log_test("GET /api/admin/analytics", True, f"Analytics: {analytics.get('total_properties')} properties, {analytics.get('total_users')} users")
            else:
                self.log_test("GET /api/admin/analytics", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("GET /api/admin/analytics", False, f"Request failed: {e}")

        # Test 3: Create property (admin only)
        property_data = {
            "name": "Test Restaurant Admin",
            "property_type": "restaurant",
            "location": "Noida",
            "address": "Test Address, Sector 18, Noida",
            "description": "Test restaurant created by admin API",
            "ambience": "Modern and elegant",
            "min_capacity": 20,
            "max_capacity": 100,
            "amenities": [{"name": "WiFi", "available": True}, {"name": "Parking", "available": True}],
            "cuisine": ["Indian", "Continental"],
            "veg_non_veg": "both",
            "parking_available": True,
            "price_per_person": 1500.0
        }
        
        try:
            response = requests.post(f"{BACKEND_URL}/properties", headers=admin_headers, json=property_data)
            if response.status_code == 200:
                property_created = response.json()
                self.log_test("POST /api/properties (admin)", True, f"Created property: {property_created.get('name')}")
            else:
                self.log_test("POST /api/properties (admin)", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("POST /api/properties (admin)", False, f"Request failed: {e}")

        # Test 4: Update property (admin only)
        try:
            # Get a property to update
            response = requests.get(f"{BACKEND_URL}/properties")
            if response.status_code == 200 and response.json():
                property_id = response.json()[0]["property_id"]
                
                update_data = {
                    "name": "Updated Test Restaurant",
                    "property_type": "restaurant",
                    "location": "Noida",
                    "address": "Updated Address",
                    "description": "Updated description",
                    "ambience": "Updated ambience",
                    "min_capacity": 25,
                    "max_capacity": 120,
                    "amenities": [{"name": "WiFi", "available": True}],
                    "cuisine": ["Indian"],
                    "veg_non_veg": "veg",
                    "parking_available": True,
                    "price_per_person": 1800.0
                }
                
                response = requests.put(f"{BACKEND_URL}/properties/{property_id}", headers=admin_headers, json=update_data)
                if response.status_code == 200:
                    self.log_test(f"PUT /api/properties/{property_id} (admin)", True, "Property updated successfully")
                else:
                    self.log_test(f"PUT /api/properties/{property_id} (admin)", False, f"Status: {response.status_code}", response.text)
            else:
                self.log_test("PUT /api/properties/{property_id} (admin)", False, "No properties available to update")
        except Exception as e:
            self.log_test("PUT /api/properties/{property_id} (admin)", False, f"Request failed: {e}")

        # Test 5: Regular user trying admin endpoints (should fail)
        if self.user_session_token:
            try:
                response = requests.get(f"{BACKEND_URL}/admin/bookings", headers=user_headers)
                if response.status_code == 403:
                    self.log_test("GET /api/admin/bookings (user)", True, "Correctly denied user access to admin endpoint")
                elif response.status_code == 401:
                    self.log_test("GET /api/admin/bookings (user)", True, "User properly challenged for authentication")
                else:
                    self.log_test("GET /api/admin/bookings (user)", False, f"Expected 403, got {response.status_code}")
            except Exception as e:
                self.log_test("GET /api/admin/bookings (user)", False, f"Request failed: {e}")

        # Test 6: Admin endpoints without auth (should fail)
        try:
            response = requests.get(f"{BACKEND_URL}/admin/analytics")
            if response.status_code == 401:
                self.log_test("GET /api/admin/analytics (no auth)", True, "Correctly returned 401 for unauthenticated request")
            else:
                self.log_test("GET /api/admin/analytics (no auth)", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("GET /api/admin/analytics (no auth)", False, f"Request failed: {e}")

    def cleanup_test_data(self):
        """Clean up test data from database"""
        print("\n=== Cleaning Up Test Data ===")
        
        cleanup_cmd = f'''mongosh --eval "
use('reservation_db');
db.users.deleteMany({{email: /test\.user\.|test\.admin\./}});
db.user_sessions.deleteMany({{session_token: /test_session/}});
db.bookings.deleteMany({{special_instructions: /Test|test/}});
db.properties.deleteMany({{name: /Test Restaurant Admin|Updated Test Restaurant/}});
print('Test data cleaned up');
"'''
        
        try:
            os.system(cleanup_cmd)
            print("✅ Test data cleaned up successfully")
        except Exception as e:
            print(f"❌ Failed to cleanup test data: {e}")

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Backend API Testing")
        print(f"Backend URL: {BACKEND_URL}")
        
        # Load test tokens
        if not self.load_test_tokens():
            print("❌ Failed to load test tokens. Aborting tests.")
            return
        
        # Run tests
        self.test_public_properties_endpoints()
        self.test_auth_endpoints()
        self.test_booking_endpoints()
        self.test_review_endpoints() 
        self.test_admin_endpoints()
        
        # Print summary
        print("\n" + "="*50)
        print("📊 TEST SUMMARY")
        print("="*50)
        
        passed = sum(1 for result in self.test_results.values() if result["success"])
        total = len(self.test_results)
        
        print(f"Total tests: {total}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {total - passed} ❌")
        print(f"Success rate: {passed/total*100:.1f}%")
        
        if total - passed > 0:
            print("\n❌ Failed tests:")
            for test_name, result in self.test_results.items():
                if not result["success"]:
                    print(f"   • {test_name}: {result['message']}")
        
        return passed == total

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️  Some tests failed. Check the logs above.")
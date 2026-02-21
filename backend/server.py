from fastapi import FastAPI, APIRouter, HTTPException, Cookie, Response, Header
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import requests
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== ENUMS ====================

class PropertyType(str, Enum):
    RESTAURANT = "restaurant"
    BANQUET = "banquet"

class VegNonVeg(str, Enum):
    VEG = "veg"
    NON_VEG = "non_veg"
    BOTH = "both"

class EventType(str, Enum):
    CORPORATE_MEETING = "corporate_meeting"
    TEAM_PARTY = "team_party"
    CLIENT_DINNER = "client_dinner"
    CONFERENCE = "conference"
    CELEBRATION = "celebration"
    OTHER = "other"

class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

# ==================== MODELS ====================

class User(BaseModel):
    user_id: str
    email: EmailStr
    name: str
    picture: Optional[str] = None
    phone: Optional[str] = None
    role: UserRole = UserRole.USER
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserSession(BaseModel):
    user_id: str
    session_token: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Amenity(BaseModel):
    name: str
    available: bool = True

class Review(BaseModel):
    review_id: str = Field(default_factory=lambda: f"review_{uuid.uuid4().hex[:12]}")
    user_id: str
    user_name: str
    rating: float  # 1-5
    comment: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Property(BaseModel):
    property_id: str = Field(default_factory=lambda: f"prop_{uuid.uuid4().hex[:12]}")
    name: str
    property_type: PropertyType
    location: str  # Noida, Greater Noida, Noida Extension
    address: str
    images: List[str] = []  # base64 encoded images
    description: str
    ambience: str
    min_capacity: int
    max_capacity: int
    amenities: List[Amenity] = []
    cuisine: List[str] = []  # Indian, Chinese, Continental, etc.
    veg_non_veg: VegNonVeg
    parking_available: bool
    price_per_person: float
    rating: float = 0.0
    reviews: List[Review] = []
    menu_image: Optional[str] = None  # base64 encoded menu
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PropertyCreate(BaseModel):
    name: str
    property_type: PropertyType
    location: str
    address: str
    images: List[str] = []
    description: str
    ambience: str
    min_capacity: int
    max_capacity: int
    amenities: List[Amenity] = []
    cuisine: List[str] = []
    veg_non_veg: VegNonVeg
    parking_available: bool
    price_per_person: float
    menu_image: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class Booking(BaseModel):
    booking_id: str = Field(default_factory=lambda: f"booking_{uuid.uuid4().hex[:12]}")
    user_id: str
    property_id: str
    property_name: str
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    pax: int
    event_type: EventType
    special_instructions: Optional[str] = None
    amount: float = 5000.0  # Minimum booking amount
    status: BookingStatus = BookingStatus.PENDING
    payment_id: Optional[str] = None
    razorpay_order_id: Optional[str] = None
    can_cancel: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BookingCreate(BaseModel):
    property_id: str
    date: str
    time: str
    pax: int
    event_type: EventType
    special_instructions: Optional[str] = None

class ReviewCreate(BaseModel):
    property_id: str
    rating: float
    comment: str

# ==================== AUTH HELPER ====================

async def get_current_user(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get current user from session token (cookie or Authorization header)"""
    token = session_token or (authorization.replace("Bearer ", "") if authorization else None)
    
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Find session
    session_doc = await db.user_sessions.find_one({"session_token": token}, {"_id": 0})
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    # Check expiry
    expires_at = session_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    # Get user
    user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="User not found")
    
    return User(**user_doc)

# Dependency function for FastAPI
async def current_user_dependency(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """FastAPI dependency for current user"""
    return await get_current_user(authorization, session_token)

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/session")
async def create_session(response: Response, session_id: str = Header(..., alias="X-Session-ID")):
    """Exchange session_id for user data and create session"""
    try:
        # Call Emergent Auth API
        auth_response = requests.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        
        if auth_response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid session ID")
        
        user_data = auth_response.json()
        
        # Check if user exists
        existing_user = await db.users.find_one({"email": user_data["email"]}, {"_id": 0})
        
        if existing_user:
            user_id = existing_user["user_id"]
            # Update user info
            await db.users.update_one(
                {"user_id": user_id},
                {"$set": {
                    "name": user_data.get("name", existing_user.get("name")),
                    "picture": user_data.get("picture", existing_user.get("picture"))
                }}
            )
        else:
            # Create new user
            user_id = f"user_{uuid.uuid4().hex[:12]}"
            new_user = User(
                user_id=user_id,
                email=user_data["email"],
                name=user_data.get("name", "User"),
                picture=user_data.get("picture"),
                role=UserRole.USER
            )
            await db.users.insert_one(new_user.dict())
        
        # Create session
        session_token = user_data["session_token"]
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        
        new_session = UserSession(
            user_id=user_id,
            session_token=session_token,
            expires_at=expires_at
        )
        await db.user_sessions.insert_one(new_session.dict())
        
        # Set cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=True,
            samesite="none",
            path="/",
            max_age=7*24*60*60
        )
        
        # Get user data
        user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
        return User(**user_doc)
        
    except Exception as e:
        logger.error(f"Session creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/auth/me")
async def get_me(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get current user info"""
    try:
        user = await get_current_user(authorization, session_token)
        return user
    except:
        raise HTTPException(status_code=401, detail="Not authenticated")

@api_router.post("/auth/logout")
async def logout(response: Response, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Logout user"""
    try:
        user = await get_current_user(authorization, session_token)
        # Delete all sessions for this user
        await db.user_sessions.delete_many({"user_id": user.user_id})
        # Clear cookie
        response.delete_cookie(key="session_token", path="/")
        return {"message": "Logged out successfully"}
    except:
        return {"message": "Logged out"}

# ==================== PROPERTY ROUTES ====================

@api_router.get("/properties")
async def get_properties(
    location: Optional[str] = None,
    property_type: Optional[PropertyType] = None,
    min_capacity: Optional[int] = None,
    max_capacity: Optional[int] = None,
    veg_non_veg: Optional[VegNonVeg] = None,
    parking: Optional[bool] = None,
    min_rating: Optional[float] = None
):
    """Get properties with filters"""
    query = {}
    
    if location:
        query["location"] = location
    if property_type:
        query["property_type"] = property_type
    if min_capacity:
        query["max_capacity"] = {"$gte": min_capacity}
    if max_capacity:
        query["min_capacity"] = {"$lte": max_capacity}
    if veg_non_veg:
        query["veg_non_veg"] = veg_non_veg
    if parking is not None:
        query["parking_available"] = parking
    if min_rating:
        query["rating"] = {"$gte": min_rating}
    
    properties = await db.properties.find(query, {"_id": 0}).to_list(100)
    return properties

@api_router.get("/properties/{property_id}")
async def get_property(property_id: str):
    """Get property details"""
    property_doc = await db.properties.find_one({"property_id": property_id}, {"_id": 0})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found")
    return property_doc

@api_router.post("/properties")
async def create_property(property_data: PropertyCreate, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Create new property (Admin only)"""
    user = await get_current_user(authorization, session_token)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    new_property = Property(**property_data.dict())
    await db.properties.insert_one(new_property.dict())
    return new_property

@api_router.put("/properties/{property_id}")
async def update_property(property_id: str, property_data: PropertyCreate, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Update property (Admin only)"""
    user = await get_current_user(authorization, session_token)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
        raise HTTPException(status_code=401, detail="Authentication required")
    
    update_data = property_data.dict()
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    result = await db.properties.update_one(
        {"property_id": property_id},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"message": "Property updated successfully"}

# ==================== BOOKING ROUTES ====================

@api_router.post("/bookings")
async def create_booking(booking_data: BookingCreate, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Create new booking"""
    user = await get_current_user(authorization, session_token)
    
    # Get property details
    property_doc = await db.properties.find_one({"property_id": booking_data.property_id}, {"_id": 0})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Create booking
    new_booking = Booking(
        user_id=user.user_id,
        property_id=booking_data.property_id,
        property_name=property_doc["name"],
        date=booking_data.date,
        time=booking_data.time,
        pax=booking_data.pax,
        event_type=booking_data.event_type,
        special_instructions=booking_data.special_instructions
    )
    
    await db.bookings.insert_one(new_booking.dict())
    return new_booking

@api_router.get("/bookings")
async def get_bookings(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get user's bookings"""
    user = await get_current_user(authorization, session_token)
    
    bookings = await db.bookings.find({"user_id": user.user_id}, {"_id": 0}).to_list(100)
    return bookings

@api_router.get("/bookings/{booking_id}")
async def get_booking(booking_id: str, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get booking details"""
    user = await get_current_user(authorization, session_token)
    
    booking_doc = await db.bookings.find_one({"booking_id": booking_id, "user_id": user.user_id}, {"_id": 0})
    if not booking_doc:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking_doc

@api_router.put("/bookings/{booking_id}/cancel")
async def cancel_booking(booking_id: str, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Cancel booking"""
    user = await get_current_user(authorization, session_token)
    
    booking_doc = await db.bookings.find_one({"booking_id": booking_id, "user_id": user.user_id}, {"_id": 0})
    if not booking_doc:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if can cancel (10 days before event)
    booking_date = datetime.strptime(booking_doc["date"], "%Y-%m-%d")
    days_until_event = (booking_date - datetime.now()).days
    
    if days_until_event < 10:
        raise HTTPException(status_code=400, detail="Cannot cancel within 10 days of event")
    
    # Update booking status
    await db.bookings.update_one(
        {"booking_id": booking_id},
        {"$set": {"status": BookingStatus.CANCELLED, "updated_at": datetime.now(timezone.utc)}}
    )
    
    return {"message": "Booking cancelled successfully"}

@api_router.put("/bookings/{booking_id}/payment")
async def update_payment(booking_id: str, payment_id: str, razorpay_order_id: str):
    """Update booking with payment details"""
    try:
        user = await get_current_user()
    except:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    result = await db.bookings.update_one(
        {"booking_id": booking_id, "user_id": user.user_id},
        {"$set": {
            "payment_id": payment_id,
            "razorpay_order_id": razorpay_order_id,
            "status": BookingStatus.CONFIRMED,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return {"message": "Payment updated successfully"}

# ==================== REVIEW ROUTES ====================

@api_router.post("/reviews")
async def create_review(review_data: ReviewCreate, authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Create review for property"""
    user = await get_current_user(authorization, session_token)
    
    # Check if property exists
    property_doc = await db.properties.find_one({"property_id": review_data.property_id}, {"_id": 0})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Create review
    new_review = Review(
        user_id=user.user_id,
        user_name=user.name,
        rating=review_data.rating,
        comment=review_data.comment
    )
    
    # Add review to property
    await db.properties.update_one(
        {"property_id": review_data.property_id},
        {"$push": {"reviews": new_review.dict()}}
    )
    
    # Update average rating
    property_doc = await db.properties.find_one({"property_id": review_data.property_id}, {"_id": 0})
    reviews = property_doc.get("reviews", [])
    avg_rating = sum(r["rating"] for r in reviews) / len(reviews) if reviews else 0
    
    await db.properties.update_one(
        {"property_id": review_data.property_id},
        {"$set": {"rating": round(avg_rating, 1)}}
    )
    
    return new_review

# ==================== ADMIN ROUTES ====================

@api_router.get("/admin/bookings")
async def get_all_bookings(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get all bookings (Admin only)"""
    user = await get_current_user(authorization, session_token)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    bookings = await db.bookings.find({}, {"_id": 0}).to_list(1000)
    return bookings

@api_router.get("/admin/analytics")
async def get_analytics(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)):
    """Get basic analytics (Admin only)"""
    user = await get_current_user(authorization, session_token)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    total_properties = await db.properties.count_documents({})
    total_bookings = await db.bookings.count_documents({})
    total_users = await db.users.count_documents({})
    confirmed_bookings = await db.bookings.count_documents({"status": BookingStatus.CONFIRMED})
    
    # Calculate total revenue
    bookings = await db.bookings.find({"status": BookingStatus.CONFIRMED}, {"_id": 0}).to_list(1000)
    total_revenue = sum(b.get("amount", 5000) for b in bookings)
    
    return {
        "total_properties": total_properties,
        "total_bookings": total_bookings,
        "total_users": total_users,
        "confirmed_bookings": confirmed_bookings,
        "total_revenue": total_revenue
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

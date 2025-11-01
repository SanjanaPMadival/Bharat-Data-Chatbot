from fastapi import APIRouter, HTTPException, Response
from datetime import datetime
from models.user_model import UserCreate, UserLogin, UserInDB, UserProfile
from database import users_collection
import bcrypt

router = APIRouter()

@router.post("/register", response_model=UserProfile)
async def register(user: UserCreate):
    # Check if email already exists
    existing = await users_collection.find_one({"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create new user document
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), salt)
    user_in_db = UserInDB(
        email=user.email,
        hashed_password=hashed_password.decode('utf-8'),
        name=user.name,
        state=user.state,
        created_at=datetime.utcnow(),
        query_count=0
    )

    # Insert into MongoDB
    await users_collection.insert_one(user_in_db.model_dump())

    # Return user profile (excluding sensitive data)
    return UserProfile(
        email=user.email,
        name=user.name,
        state=user.state,
        created_at=user_in_db.created_at,
        query_count=0
    )

@router.post("/login")
async def login(response: Response, user: UserLogin):
    # Find user and verify password
    db_user = await users_collection.find_one({"email": user.email})
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not bcrypt.checkpw(user.password.encode('utf-8'), db_user["hashed_password"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Update last login time
    await users_collection.update_one(
        {"email": user.email},
        {
            "$set": {"last_login": datetime.utcnow()},
            "$inc": {"login_count": 1}
        }
    )

    # Return user profile
    return {
        "email": db_user["email"],
        "name": db_user["name"],
        "state": db_user.get("state"),
        "query_count": db_user.get("query_count", 0),
        "message": "Login successful"
    }

@router.get("/profile", response_model=UserProfile)
async def get_profile(email: str):
    """Get user profile information"""
    user = await users_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserProfile(
        email=user["email"],
        name=user["name"],
        state=user.get("state"),
        created_at=user["created_at"],
        query_count=user.get("query_count", 0)
    )

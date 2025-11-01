from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    """Model for user registration"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)  # bcrypt limitation
    name: str
    state: Optional[str] = None  # User's state in India (useful for region-specific queries)

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "strongpassword123",
                "name": "John Doe",
                "state": "Karnataka"
            }
        }

class UserLogin(BaseModel):
    """Model for user login"""
    email: EmailStr
    password: str

class UserInDB(BaseModel):
    """Model for how users are stored in MongoDB"""
    email: EmailStr
    hashed_password: str
    name: str
    state: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    query_count: int = 0  # Track number of queries made

class UserProfile(BaseModel):
    """Model for returning user info (without sensitive data)"""
    email: EmailStr
    name: str
    state: Optional[str] = None
    created_at: datetime
    query_count: int

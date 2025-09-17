from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    age: int
    password: str
    # Additional athlete profile fields
    dob: Optional[str] = None
    sport: Optional[str] = None
    gender: Optional[str] = None
    region: Optional[str] = None
    sai_id: Optional[str] = None
    aadhaar: Optional[str] = None
    wants_official_verification: Optional[bool] = False

class UserLogin(BaseModel):
    email: EmailStr
    password: str


class SubmissionIn(BaseModel):
    email: EmailStr
    test_type: str  # e.g., "situps", "vertical_jump", "sprint"
    value: str      # store as string to support reps/cm/sec uniformly
    score: Optional[int] = None
    verified: Optional[bool] = False
    video_url: Optional[str] = None
    created_at: Optional[datetime] = None

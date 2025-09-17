from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from app.database import users_collection, submissions_collection
from app.models import UserRegister, UserLogin, SubmissionIn
from app.utils import hash_password, verify_password
from app.auth import create_access_token

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this in production for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.post("/register")
def register_user(user: UserRegister):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = hash_password(user.password)
    user_dict = {
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "password": hashed,
        "dob": user.dob,
        "sport": user.sport,
        "gender": user.gender,
        "region": user.region,
        "sai_id": user.sai_id,
        "aadhaar": user.aadhaar,
        "wants_official_verification": user.wants_official_verification,
    }
    users_collection.insert_one(user_dict)
    return {"message": "User registered successfully"}

@app.post("/login")
def login_user(user: UserLogin):
    record = users_collection.find_one({"email": user.email})
    if not record or not verify_password(user.password, record["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"email": user.email, "name": record["name"]})
    user_payload = {
        "name": record.get("name"),
        "email": record.get("email"),
        "age": record.get("age"),
        "dob": record.get("dob"),
        "sport": record.get("sport"),
        "gender": record.get("gender"),
        "region": record.get("region"),
        "sai_id": record.get("sai_id"),
    }
    return {"access_token": token, "token_type": "bearer", "user": user_payload}


@app.post("/submissions")
def create_submission(sub: SubmissionIn):
    # Require a video_url to consider the submission valid (per requirement)
    if not sub.video_url:
        raise HTTPException(status_code=400, detail="video_url is required to save a submission")
    doc = {
        "email": sub.email,
        "test_type": sub.test_type,
        "value": sub.value,
        "score": sub.score,
        "verified": sub.verified or False,
        "video_url": sub.video_url,
        "created_at": sub.created_at or datetime.utcnow(),
    }
    submissions_collection.insert_one(doc)
    return {"message": "Submission saved", "submission": {
        "email": doc["email"],
        "test_type": doc["test_type"],
        "value": doc["value"],
        "score": doc["score"],
        "verified": doc["verified"],
        "video_url": doc["video_url"],
        "created_at": doc["created_at"].isoformat(),
    }}


@app.get("/summary")
def get_summary(email: str):
    """Return dashboard summary for a user. If no submissions, return zeros/empty lists."""
    cursor = submissions_collection.find({"email": email}).sort("created_at", -1)
    submissions = list(cursor)
    if not submissions:
        return {
            "totals": {"tests": 0},
            "recent": [],
            "by_test": {},
        }

    recent = []
    by_test = {}
    for doc in submissions:
        item = {
            "test_type": doc.get("test_type"),
            "value": doc.get("value"),
            "score": doc.get("score"),
            "verified": doc.get("verified", False),
            "created_at": doc.get("created_at").isoformat() if doc.get("created_at") else None,
        }
        if len(recent) < 5:
            recent.append(item)
        # keep latest per test_type
        t = doc.get("test_type")
        if t not in by_test:
            by_test[t] = item

    return {
        "totals": {"tests": len(submissions)},
        "recent": recent,
        "by_test": by_test,
    }

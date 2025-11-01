from fastapi import APIRouter, HTTPException
import bcrypt
from ai.agent import get_ai_response
from database import queries_collection, users_collection

router = APIRouter()


@router.post("/query")
async def query_ai(request: dict):
    """Simple auth: require email and password on each query request.

    This avoids JWT/session complexity. Frontend should send the same
    credentials used to login when calling /api/query.
    """
    user_email = request.get("email")
    password = request.get("password")
    question = request.get("message")
    provider = request.get("provider")  # optional: 'gemini' (ignored if not set)

    if not user_email or not password or not question:
        raise HTTPException(status_code=400, detail="Missing email, password or question")

    # Verify credentials against MongoDB
    user = await users_collection.find_one({"email": user_email})
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password using bcrypt
    if not bcrypt.checkpw(password.encode('utf-8'), user["hashed_password"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    ai_response = await get_ai_response(question, provider=provider)

    await queries_collection.insert_one({
        "email": user_email,
        "question": question,
        "provider": provider or None,
        "response": ai_response.get("answer"),
        "sources": ai_response.get("sources", [])
    })

    # Increment the user's query count
    await users_collection.update_one(
        {"email": user_email},
        {"$inc": {"query_count": 1}}
    )

    return ai_response
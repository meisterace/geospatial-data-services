from fastapi import HTTPException, Request, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.database import get_db
from app.models import TokenUsage

def verify_token(request: Request, db: Session = Depends(get_db)):
    # Extract token from Authorization header (expecting "Bearer <token>")
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Token missing")

    # Remove 'Bearer ' if it's there to just get the token string
    if token.startswith("Bearer "):
        token = token[len("Bearer "):]

    # Query the database for the token
    token_record = db.query(TokenUsage).filter_by(token=token).first()

    if not token_record:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Check if token is expired
    if datetime.now(timezone.utc) > token_record.expires_at:
        raise HTTPException(status_code=401, detail="Token expired")

    # Check if token is already used
    if token_record.status:
        raise HTTPException(status_code=401, detail="Token already used")

    # Update token usage - increment usage count and last used time
    token_record.usage_count += 1
    token_record.last_used_at = datetime.now(timezone.utc)
    db.commit()

    return token_record

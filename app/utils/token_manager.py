from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.models import Passphrase, TokenUsage
import random
import string
from passlib.context import CryptContext

# Initialize password context for passphrase hashing and verification
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Generate a unique 16-character alphanumeric token
def generate_unique_token(db: Session) -> str:
    while True:
        token = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
        if not db.query(TokenUsage).filter_by(token=token).first():
            return token

# Authenticate a client using client_id and passphrase and generate a token
def authenticate_and_generate_token(db: Session, client_id: str, passphrase: str):
    # Retrieve passphrase details from the database
    client_passphrase = db.query(Passphrase).filter_by(client_id=client_id).first()

    if not client_passphrase:
        return {"error": "Client ID not found"}

    # Check if the passphrase has expired
    if datetime.now(timezone.utc) > client_passphrase.expires_at:
        return {"error": "Passphrase expired"}

    # Check if the passphrase has already been used
    if client_passphrase.status:
        return {"error": "Passphrase already used"}

    # Verify the passphrase
    if not pwd_context.verify(passphrase, client_passphrase.hashed_passphrase):
        return {"error": "Invalid passphrase"}

    # Generate a unique token for the client
    token = generate_unique_token(db)

    # Store the token in the database
    token_entry = TokenUsage(
        token=token,
        client_id=client_id,
        passphrase_id=client_passphrase.id,
        usage_count=0,
        authenticated_at=datetime.now(timezone.utc),
        last_used_at=None,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),  # Token expires in 24 hours
        status=False  # Token is initially unused
    )

    # Mark the passphrase as used
    client_passphrase.status = True
    client_passphrase.authenticated_at = datetime.now(timezone.utc)

    # Commit changes to the database
    db.add(token_entry)
    db.commit()

    return {"token": token, "expires_at": token_entry.expires_at}

# Track token usage
def use_token(db: Session, token: str):
    # Retrieve the token record from the database
    token_record = db.query(TokenUsage).filter_by(token=token).first()

    if not token_record:
        return {"error": "Token not found"}

    # Check if the token has expired
    if datetime.now(timezone.utc) > token_record.expires_at:
        token_record.status = True  # Mark the token as expired
        db.commit()
        return {"error": "Token expired"}

    # Increment the usage count and update the last used time
    token_record.usage_count += 1
    token_record.last_used_at = datetime.now(timezone.utc)

    # Commit the updated token record to the database
    db.commit()

    return {"message": "Token used successfully", "usage_count": token_record.usage_count}

# Utility function to check if the token is valid (within 24 hours of generation)
def is_token_valid(db: Session, token: str) -> bool:
    token_record = db.query(TokenUsage).filter_by(token=token).first()

    if not token_record:
        return False

    if datetime.now(timezone.utc) > token_record.expires_at:
        return False

    return True

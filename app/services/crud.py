from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.models import Client, TokenUsage, Passphrase
import random
import string
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Generate a unique 4-character client ID
def generate_unique_client_id(db: Session) -> str:
    while True:
        client_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        if not db.query(Passphrase).filter_by(client_id=client_id).first():
            return client_id

# Generate a unique 10-character passphrase and hash it
def generate_unique_passphrase(db: Session) -> tuple[str, str]:
    while True:
        passphrase = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        hashed_passphrase = pwd_context.hash(passphrase)
        if not db.query(Passphrase).filter_by(passphrase_hash=hashed_passphrase).first():
            return passphrase, hashed_passphrase

# Create a new client with a client ID and passphrase
def create_client(db: Session):
    client_id = generate_unique_client_id(db)
    raw_passphrase, hashed_passphrase = generate_unique_passphrase(db)

    new_client = Client(client_id=client_id, created_at=datetime.now(timezone.utc))
    db.add(new_client)
    db.commit()

    expiration_time = datetime.now(timezone.utc) + timedelta(minutes=5)
    new_passphrase = Passphrase(
        client_id=client_id,
        passphrase_hash=hashed_passphrase,
        created_at=datetime.now(timezone.utc),
        expires_at=expiration_time
    )
    db.add(new_passphrase)
    db.commit()

    return {"client_id": client_id, "passphrase": raw_passphrase, "expires_at": expiration_time}

# Generate a unique 16-character token
def generate_unique_token(db: Session) -> str:
    while True:
        token = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
        if not db.query(TokenUsage).filter_by(token=token).first():
            return token

# Authenticate a client and generate a token
def authenticate_client(db: Session, client_id: str, passphrase: str):
    client_passphrase = db.query(Passphrase).filter_by(client_id=client_id).first()

    if not client_passphrase:
        return {"error": "Client ID not found"}

    if datetime.now(timezone.utc) > client_passphrase.expires_at:
        return {"error": "Passphrase expired"}

    if not pwd_context.verify(passphrase, client_passphrase.passphrase_hash):
        return {"error": "Invalid passphrase"}

    # Mark client and passphrase as used
    client = db.query(Client).filter_by(client_id=client_id).first()
    if client:
        client.status = True  # Mark the client as used
    client_passphrase.is_used = 1  # Mark passphrase as used
    client_passphrase.authenticated_at = datetime.now(timezone.utc)
    db.commit()

    # Generate a unique token
    token = generate_unique_token(db)

    # Store token usage
    token_entry = TokenUsage(
        token=token,
        client_id=client_id,
        passphrase_id=client_passphrase.id,
        usage_count=0,
        authenticated_at=datetime.now(timezone.utc),
        last_used_at=None,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    db.add(token_entry)
    db.commit()

    return {"token": token, "message": "Authentication successful"}

# Track token usage
def use_token(db: Session, token: str):
    token_record = db.query(TokenUsage).filter_by(token=token).first()

    if not token_record:
        return {"error": "Token not found"}

    # Increment usage count & update timestamp
    token_record.usage_count += 1
    token_record.last_used_at = datetime.now(timezone.utc)

    db.commit()
    return {"message": "Token used successfully", "usage_count": token_record.usage_count}

# Validate token before accessing protected resources
def validate_token(db: Session, token: str):
    token_record = db.query(TokenUsage).filter_by(token=token).first()

    if not token_record:
        return {"error": "Token not found"}

    # Check if token has expired
    if token_record.expires_at < datetime.now(timezone.utc):
        return {"error": "Token expired"}

    # Ensure token is not already used
    if token_record.status:
        return {"error": "Token already used"}

    return token_record

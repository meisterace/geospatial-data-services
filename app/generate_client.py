import random
import string
from datetime import datetime, timedelta
from passlib.context import CryptContext
from app.database import SessionLocal
from app.models import Client, Passphrase, TokenUsage
from sqlalchemy.orm import Session  # Import the correct Session type for typing

# Initialize password context
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Helper function to generate a random alphanumeric passphrase
def generate_passphrase(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

# Helper function to generate a 4-character client ID
def generate_client_id():
    return ''.join(random.choices(string.digits, k=4))

# Function to generate and store client
def generate_and_store_client(db: Session):  # Type hint the db parameter with Session
    client_id = generate_client_id()  # Generate the client ID
    passphrase = generate_passphrase()  # Generate the passphrase
    passphrase_hash = pwd_context.hash(passphrase)  # Hash the passphrase
    
    # Set expiration for passphrase (e.g., 24 hours from now)
    expires_at = datetime.now() + timedelta(days=1)
    
    # Create client entry
    client = Client(client_id=client_id, created_at=datetime.now(), status=False)
    db.add(client)  # Add client to the session
    db.commit()  # Commit the changes to the database
    db.refresh(client)  # Refresh the client object with the committed data

    # Create passphrase entry
    passphrase_entry = Passphrase(
        client_id=client_id,
        passphrase_hash=passphrase_hash,
        created_at=datetime.now(),
        expires_at=expires_at,
        authenticated_at=None,  # Not authenticated yet
        status=False  # Passphrase is initially unused
    )
    db.add(passphrase_entry)  # Add passphrase to the session
    db.commit()  # Commit the changes to the database
    db.refresh(passphrase_entry)  # Refresh the passphrase object with the committed data

    # Generate token for the client (if needed)
    token = generate_token(client_id)
    
    # Create token usage entry
    token_entry = TokenUsage(
        token=token,
        client_id=client_id,
        passphrase_id=passphrase_entry.id,
        usage_count=0,
        authenticated_at=datetime.now(),
        expires_at=datetime.now() + timedelta(days=1),  # Token expires in 24 hours
        status=False  # Token is initially unused
    )
    db.add(token_entry)  # Add token usage to the session
    db.commit()  # Commit the changes to the database

    return client_id, passphrase, datetime.now()

# Helper function to generate a unique token
def generate_token(client_id):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=16))

# Main function to run the script
def main():
    db = SessionLocal()  # db is a Session instance created by SessionLocal()
    try:
        client_id, passphrase, generated_at = generate_and_store_client(db)
        print(f"Generated client ID: {client_id}")
        print(f"Generated passphrase: {passphrase}")
        print(f"Passphrase generated at: {generated_at}")
    finally:
        db.close()

if __name__ == "__main__":
    main()

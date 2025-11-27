from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base

class Client(Base):
    __tablename__ = "clients"

    client_id = Column(String(4), primary_key=True, unique=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    status = Column(Boolean, default=False)  # False for unused, True for used

    # Relationships
    passphrase = relationship("Passphrase", back_populates="client", uselist=False)
    tokens = relationship("TokenUsage", back_populates="client")

class Passphrase(Base):
    __tablename__ = "passphrases"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String(4), ForeignKey("clients.client_id"), unique=True)
    passphrase_hash = Column(String, nullable=False)  # Store passphrase as hash
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)  # Expiration date
    authenticated_at = Column(DateTime, nullable=True)  # When the passphrase was used
    status = Column(Boolean, default=False)  # False for unused, True for used

    # Relationships
    client = relationship("Client", back_populates="passphrase")

class TokenUsage(Base):
    __tablename__ = "token_usage"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(16), unique=True, index=True, nullable=False)
    client_id = Column(String(4), ForeignKey("clients.client_id"))
    passphrase_id = Column(Integer, ForeignKey("passphrases.id"))
    usage_count = Column(Integer, default=0)  # Tracks number of uses
    authenticated_at = Column(DateTime, nullable=False)
    last_used_at = Column(DateTime, nullable=True)  # When the token was last used
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)  # Expiration date for the token
    status = Column(Boolean, default=False)  # False for unused, True for used

    # Relationships
    client = relationship("Client", back_populates="tokens")
    passphrase = relationship("Passphrase")

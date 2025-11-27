from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.generate_client import generate_token
from app.services import crud
from app.schemas.schemas import TokenRequest
from app.services.crud import authenticate_client, use_token
from app.schemas.schemas import ClientAuthenticateRequest, ClientAuthenticateResponse, TokenUsageResponse
from app.utils.token_manager import authenticate_and_generate_token, generate_unique_token
from datetime import datetime, timezone

router = APIRouter()

@router.post("/authenticate")
def authenticate(request: TokenRequest, db: Session = Depends(get_db)):
    client_id = request.client_id
    passphrase = request.passphrase
    
    result = crud.authenticate_client(db, client_id, passphrase)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return {"message": "Authentication successful"}


@router.post("/generate-token")
def generate_token(request: TokenRequest, db: Session = Depends(get_db)):
    client_id = request.client_id
    passphrase = request.passphrase
    
    result = crud.authenticate_client(db, client_id, passphrase)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return {"token": result["token"], "expires_at": result["expires_at"]}


@router.post("/use-token", response_model=TokenUsageResponse)
def use_token_endpoint(token: str, db: Session = Depends(get_db)):
    """
    Marks a token as used and tracks its usage count.
    Also checks if the token has expired (24 hours after generation).
    """
    result = use_token(db, token)
    if "error" in result:
        raise HTTPException(status_code=401, detail=result["error"])

    return {
        "message": result["message"],
        "usage_count": result["usage_count"],
        "last_used_at": result.get("last_used_at")
    }

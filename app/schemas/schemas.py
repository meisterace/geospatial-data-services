from fastapi import UploadFile
from pydantic import BaseModel
from typing import Optional, List
from enum import Enum

class ClientAuthenticateRequest(BaseModel):
    """
    Schema for the client authentication request.
    """
    client_id: str
    passphrase: str

class ClientAuthenticateResponse(BaseModel):
    """
    Schema for the response after client authentication.
    """
    success: bool
    message: str

class TokenUsageResponse(BaseModel):
    """
    Schema for the response when a client uses a token.
    """
    message: str
    usage_count: int
    last_used_at: Optional[str] = None

class FormatOption(str, Enum):
    pdf = "pdf"
    geojson = "geojson"
    both = "both"

class VoronoiRequest(BaseModel):
    points: List[List[float]]
    boundary: Optional[List[List[float]]] = None
    output_format: Optional[FormatOption] = FormatOption.both

class PdfRequest(BaseModel):
    file: UploadFile
    columns: Optional[List[str]] = None
    pdf_title: Optional[str] = None
    show_title: Optional[bool] = True

class PdfResponse(BaseModel):
    message: str
    path: str

class TokenRequest(BaseModel):
    client_id: str
    passphrase: str

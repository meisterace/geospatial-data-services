from fastapi import APIRouter, UploadFile, HTTPException, Form, Depends
from sqlalchemy.orm import Session  # <-- Add this import
from app.services.voronoi_service import process_voronoi
from app.utils.auth_middleware import verify_token
from app.database import get_db
from enum import Enum

router = APIRouter()

class FormatOption(str, Enum):
    pdf = "pdf"
    geojson = "geojson"
    both = "both"

@router.post("/generate-voronoi/")
async def create_voronoi(
    file: UploadFile,
    choose_format: FormatOption = Form(...),
    pdf_title: str = Form(None),
    show_title: bool = Form(True),
    token: str = Depends(verify_token),  # Shared token-based authentication
    db: Session = Depends(get_db)  # <-- Here you use Session from SQLAlchemy
):
    try:
        # Check if the token is valid (this happens inside verify_token)
        # Pass choose_format.value, pdf_title, and show_title to the service function
        result = await process_voronoi(file, choose_format.value, pdf_title, show_title)

        return {"message": "Voronoi diagram generated successfully", "paths": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

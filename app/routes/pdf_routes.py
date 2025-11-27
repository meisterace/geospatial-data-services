from fastapi import APIRouter, UploadFile, HTTPException, Query, Form, Depends
from app.services.pdf_service import process_pdf
from app.utils.auth_middleware import verify_token
from app.database import get_db
from sqlalchemy.orm import Session
from typing import List, Optional

router = APIRouter()

@router.post("/generate-pdf/")
async def create_pdf(
    file: UploadFile,
    columns: Optional[List[str]] = Query(None),
    pdf_title: str = Form(None),
    show_title: bool = Form(True),
    token: str = Depends(verify_token),  # Token-based authentication
    db: Session = Depends(get_db)
):
    """
    Convert an uploaded CSV/Excel file to a PDF.
    """
    try:
        # Check if the token is valid (this happens inside verify_token)
        # Process the file to generate the PDF
        file_path = await process_pdf(file, columns, pdf_title, show_title)
        
        return {"message": "PDF generated successfully", "path": file_path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

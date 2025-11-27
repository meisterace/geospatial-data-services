import pandas as pd
from fastapi import UploadFile
from io import BytesIO
from app.config import ALLOWED_EXTENSIONS

def read_file(file: UploadFile):
    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file.file)
        elif file.filename.endswith('.xlsx'):
            df = pd.read_excel(BytesIO(file.file.read()))
        else:
            raise ValueError("Unsupported file format. Please upload a CSV or XLSX file.")
        return df
    except Exception as e:
        raise ValueError(f"Failed to read file: {str(e)}")
    
def validate_file(file):
    extension = file.filename.split(".")[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Invalid file type: {extension}")

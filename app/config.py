import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Security settings
DATABASE_URL = os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
TOKEN_EXPIRATION_MINUTES = 240  # Token expiration time in minutes

# Allowed file extensions for upload
ALLOWED_EXTENSIONS = {"csv", "xlsx"}

# PDF Configuration
PDF_PAGE_SIZE = "A3"
PDF_FONT = "Helvetica"
PDF_FONT_SIZE = 10

# Voronoi Configuration
VORONOI_MARGIN = 0.1

# Debug Settings
DEBUG = True

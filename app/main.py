from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from app.routes.pdf_routes import router as pdf_router
from app.routes.voronoi_routes import router as voronoi_router
from app.routes.client_routes import router as client_router
from app.utils.auth_middleware import verify_token

# OAuth2 and JWT handling
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/client/authorize")

# Main FastAPI instance (single app for both client and admin)
app = FastAPI(title="SERVICES_SQUIRREL API", docs_url="/docs")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Clients can access PDF & Voronoi services (with authentication)
app.include_router(pdf_router, prefix="/api/pdf", tags=["PDF"], dependencies=[Depends(verify_token)])
app.include_router(voronoi_router, prefix="/api/voronoi", tags=["Voronoi"], dependencies=[Depends(verify_token)])
app.include_router(client_router, prefix="/api/client", tags=["Client"])

# Root Route
@app.get("/")
def root():
    return {"message": "SERVICES_SQUIRREL API is running!"}

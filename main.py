from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uvicorn

# --- Application Setup ---
app = FastAPI()

# --- Dynamic Path Configuration ---
# This ensures paths work no matter where you run the script from.
BASE_DIR = Path(__file__).resolve().parent
WEBSITES_DIR = BASE_DIR / "websites" # Assumes main.py is in the project root

# --- API Router ---
# The try-except block handles the case where routes might not be created yet.
try:
    from routes import router as api_router
    app.include_router(api_router, prefix="/api")
except ImportError:
    print("Warning: routes.py not found. API endpoints will not be available.")
    api_router = None


# --- Static Files and Frontend Pages ---
# This section serves your HTML, CSS, and JS files.
app.mount("/shared", StaticFiles(directory=WEBSITES_DIR / "shared"), name="shared")

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=FileResponse)
async def read_root():
    home_page_path = WEBSITES_DIR / "homePage" / "index.html"
    if not home_page_path.is_file():
        raise HTTPException(status_code=404, detail="HomePage index.html not found")
    return home_page_path

@app.get("/{page_name:path}", response_class=FileResponse)
async def read_page(page_name: str):
    if ".." in page_name:
        raise HTTPException(status_code=404, detail="Page not found")
        
    page_path = WEBSITES_DIR / page_name / "index.html"
    if page_path.is_file():
        return page_path
        
    asset_path = WEBSITES_DIR / page_name
    if asset_path.is_file():
        return asset_path

    raise HTTPException(status_code=404, detail="Page or asset not found")


# --- Server Startup ---
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )


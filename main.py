import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from adapters.filesystem_adapter import FileSystemAdapter
from adapters.cyberleninka_adapter import CyberLeninkaAdapter
from adapters.openrouter_adapter import OpenRouterAdapter
from adapters.web_adapter import router as web_router
from core.use_cases import CyberLeninkaApp

# Initialize Adapters (Driven)
fs_adapter = FileSystemAdapter()
cl_adapter = CyberLeninkaAdapter()
ai_adapter = OpenRouterAdapter()

# Initialize Core (Use Cases)
app_core = CyberLeninkaApp(storage=fs_adapter, cyberleninka=cl_adapter, ai=ai_adapter)

# Initialize Web Adapter (Driving)
app = FastAPI(title="CyberLeninka Parser Pro (Hexagonal)")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Inject Core into App State for Dependency Injection in Router
app.state.core = app_core

# Include Router
app.include_router(web_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from core.ports import IUserInterfacePort
from core.models import SearchRequest

router = APIRouter()
templates = Jinja2Templates(directory="static/templates")

# Dependency injection helper
# In a real app, we might use a DI framework or app.state.
# For simplicity, we'll assume the app instance has the core logic injected.
# But APIRouter doesn't easily access app state in a clean way without Request.
# We will use `request.app.state.core` where we will store the CyberLeninkaApp instance.

def get_core(request: Request) -> IUserInterfacePort:
    return request.app.state.core

@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/api/v1/library")
async def get_library(core: IUserInterfacePort = Depends(get_core)):
    data = await core.get_library()
    # Convert models to dicts if needed, or FastAPI handles Pydantic models automatically.
    return {"data": data}

@router.post("/api/v1/parse_local/{folder_id}")
async def parse_local_pdf(folder_id: str, core: IUserInterfacePort = Depends(get_core)):
    try:
        return await core.parse_local_pdf(folder_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/parse/articles")
async def parse_articles(info: SearchRequest, core: IUserInterfacePort = Depends(get_core)):
    try:
        result = await core.search_and_download(info)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/api/v1/files/clear")
async def clear_files(core: IUserInterfacePort = Depends(get_core)):
    removed = await core.clear_files()
    return {"cleared": removed}

from pydantic import BaseModel
from typing import List, Optional, Dict

class SearchRequest(BaseModel):
    search_query: str
    start_from: int = 0
    items_per_page: int = 10

class LibraryItem(BaseModel):
    folder_id: str
    filename: str
    size_mb: float
    has_txt: bool
    previews: Dict[str, str] = {}

class Article(BaseModel):
    title: str
    annotation: str
    link: str

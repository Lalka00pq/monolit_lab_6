from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from core.models import LibraryItem, Article, SearchRequest

class IUserInterfacePort(ABC):
    """Driving Port (Input)"""
    @abstractmethod
    async def get_library(self) -> List[LibraryItem]:
        pass

    @abstractmethod
    async def parse_local_pdf(self, folder_id: str) -> Dict[str, str]:
        pass

    @abstractmethod
    async def search_and_download(self, request: SearchRequest) -> str:
        pass

    @abstractmethod
    async def clear_files(self) -> int:
        pass

class ICyberLeninkaPort(ABC):
    """Driven Port (Output)"""
    @abstractmethod
    def search(self, query: str, start_from: int, items_per_page: int) -> List[Article]:
        pass

    @abstractmethod
    def download_pdf(self, link: str, folder_path: str, filename: str) -> str:
        pass

class IAiAssistantPort(ABC):
    """Driven Port (Output)"""
    @abstractmethod
    def analyze_text(self, text: str, title: str) -> Optional[str]:
        pass

    @abstractmethod
    def create_annotation(self, text: str, title: str) -> Optional[str]:
        pass

    @abstractmethod
    def create_summary(self, text: str, title: str) -> Optional[str]:
        pass

class IFileStoragePort(ABC):
    """Driven Port (Output)"""
    @abstractmethod
    def list_library_folders(self) -> List[Any]: # Returns Path objects or similar
        pass

    @abstractmethod
    def get_pdf_in_folder(self, folder_path: Any) -> Any:
        pass

    @abstractmethod
    def check_txt_files(self, folder_path: Any, base_name: str) -> bool:
        pass

    @abstractmethod
    def read_previews(self, folder_path: Any, base_name: str) -> Dict[str, str]:
        pass

    @abstractmethod
    def extract_text_from_pdf(self, pdf_path: Any) -> str:
        pass

    @abstractmethod
    def save_text_file(self, path: Any, content: str):
        pass

    @abstractmethod
    def clear_all(self) -> int:
        pass
    
    @abstractmethod
    def create_folder(self, path: str):
        pass

    @abstractmethod
    def get_storage_path(self, folder_id: str) -> Any:
        pass

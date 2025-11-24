import shutil
from pathlib import Path
from typing import List, Any, Dict
import pdfplumber
from core.ports import IFileStoragePort

class FileSystemAdapter(IFileStoragePort):
    def __init__(self, base_dir: str = "./files"):
        self.base_dir = Path(base_dir)
        if not self.base_dir.exists():
            self.base_dir.mkdir(parents=True, exist_ok=True)

    def list_library_folders(self) -> List[Path]:
        if not self.base_dir.exists():
            return []
        return sorted(
            [d for d in self.base_dir.iterdir() if d.is_dir() and d.name.isdigit()],
            key=lambda x: int(x.name)
        )

    def get_pdf_in_folder(self, folder_path: Path) -> Any:
        pdf_files = list(folder_path.glob("*.pdf"))
        return pdf_files[0] if pdf_files else None

    def check_txt_files(self, folder_path: Path, base_name: str) -> bool:
        path_article = folder_path / f"{base_name}_article.txt"
        path_annotation = folder_path / f"{base_name}_annotation.txt"
        path_summary = folder_path / f"{base_name}_summary.txt"
        return path_article.exists() and path_annotation.exists() and path_summary.exists()

    def read_previews(self, folder_path: Path, base_name: str) -> Dict[str, str]:
        def read_head(path, limit):
            try:
                text = path.read_text(encoding="utf-8")
                return text[:limit] + ("..." if len(text) > limit else "")
            except: return "Ошибка чтения"

        return {
            "article": read_head(folder_path / f"{base_name}_article.txt", 3000),
            "annotation": read_head(folder_path / f"{base_name}_annotation.txt", 1000),
            "summary": read_head(folder_path / f"{base_name}_summary.txt", 1500)
        }

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        full_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text: full_text += text + "\n"
        except Exception as e:
            print(f"Error reading PDF {pdf_path}: {e}")
            return ""
        return full_text

    def save_text_file(self, path: Path, content: str):
        path.write_text(content, encoding="utf-8")

    def clear_all(self) -> int:
        removed = 0
        if self.base_dir.exists():
            for item in self.base_dir.iterdir():
                if item.is_dir():
                    shutil.rmtree(item)
                    removed += 1
                else:
                    item.unlink()
                    removed += 1
        return removed

    def create_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)

    def get_storage_path(self, folder_id: str) -> Path:
        return self.base_dir / folder_id

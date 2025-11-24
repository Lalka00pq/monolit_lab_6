from typing import List, Dict
import re
from core.ports import IUserInterfacePort, ICyberLeninkaPort, IAiAssistantPort, IFileStoragePort
from core.models import LibraryItem, SearchRequest

class CyberLeninkaApp(IUserInterfacePort):
    def __init__(self, 
                 storage: IFileStoragePort, 
                 cyberleninka: ICyberLeninkaPort, 
                 ai: IAiAssistantPort):
        self.storage = storage
        self.cyberleninka = cyberleninka
        self.ai = ai

    async def get_library(self) -> List[LibraryItem]:
        folders = self.storage.list_library_folders()
        library_data = []
        for folder in folders:
            pdf_file = self.storage.get_pdf_in_folder(folder)
            if not pdf_file:
                continue
            
            base_name = pdf_file.stem
            has_txt = self.storage.check_txt_files(folder, base_name)
            
            previews = {}
            if has_txt:
                previews = self.storage.read_previews(folder, base_name)

            library_data.append(LibraryItem(
                folder_id=folder.name,
                filename=pdf_file.name,
                size_mb=round(pdf_file.stat().st_size / (1024 * 1024), 2),
                has_txt=has_txt,
                previews=previews
            ))
        return library_data

    async def parse_local_pdf(self, folder_id: str) -> Dict[str, str]:
        # Note: In a real app, we might want to pass the path directly or handle it in the adapter.
        # Here we assume the storage adapter knows where 'files' are.
        # But wait, the port definition for list_library_folders returns paths.
        # We need a way to get a specific folder by ID.
        # For now, let's assume we can reconstruct the path or the storage handles it.
        # Let's rely on the storage to find the folder by ID or we iterate.
        # Simpler: The storage adapter should probably have a method `get_folder_by_id`.
        # But I defined `list_library_folders`. Let's stick to the plan and maybe extend the port if needed.
        # Actually, `parse_local_pdf` in original code constructs path `FILES_DIR / folder_id`.
        # So I will assume the storage adapter works with `pathlib.Path` objects mostly.
        
        # We need to find the folder path.
        # Let's assume the storage has a root path and we can just join.
        # But `IFileStoragePort` is abstract.
        # Let's add `get_folder_path(folder_id)` to the port?
        # Or just iterate. Iterating is safe.
        
        folders = self.storage.list_library_folders()
        folder_path = next((f for f in folders if f.name == folder_id), None)
        
        if not folder_path:
            raise Exception("Папка не найдена") # Should be a custom exception

        pdf_file = self.storage.get_pdf_in_folder(folder_path)
        if not pdf_file:
            raise Exception("PDF не найден")

        full_text = self.storage.extract_text_from_pdf(pdf_file)
        if not full_text:
             raise Exception("Не удалось извлечь текст")

        # Heuristic Logic (Business Logic)
        anno_match = re.search(r'(Аннотация|Abstract|Annotation)[:\.]?\s*(.*?)(Ключевые слова|Keywords|Введение|Introduction)', full_text, re.DOTALL | re.IGNORECASE)
        annotation_text = anno_match.group(2).strip() if anno_match else "Аннотация не найдена автоматически."

        sentences = full_text.replace('\n', ' ').split('. ')
        summary_text = ". ".join([s for i, s in enumerate(sentences) if i % 15 == 0])

        base_name = pdf_file.stem
        self.storage.save_text_file(folder_path / f"{base_name}_article.txt", full_text)
        self.storage.save_text_file(folder_path / f"{base_name}_annotation.txt", annotation_text)
        self.storage.save_text_file(folder_path / f"{base_name}_summary.txt", summary_text)

        return {"status": "ok"}

    async def search_and_download(self, request: SearchRequest) -> str:
        articles = self.cyberleninka.search(request.search_query, request.start_from, request.items_per_page)
        
        # We need to know where to save. The original code used `FILES_DIR / {i+1}`.
        # But `i` depends on existing folders? Or just the index in the search result?
        # Original code: `if not os.path.exists(f"{parser_config.LOAD_DIR}/{i+1}")` where i is enumerate(articles).
        # This overwrites existing folders 1, 2, 3... if we search again?
        # Yes, original code seems to overwrite or use 1..10 based on search result index.
        # Wait, `download_data` in `parser.py`: `for i, article in enumerate(data.get('articles', [])): ... f"{parser_config.LOAD_DIR}/{i+1}"`
        # It uses 1-based index from the search results.
        
        for i, article in enumerate(articles):
            folder_id = str(i + 1)
            folder_path = self.storage.get_storage_path(folder_id)
            
            if not folder_path.exists():
                self.storage.create_folder(folder_path)
            
            filename = f"{article.title}.pdf" # Sanitize? Original code used title_clean
            # Note: The adapter should handle sanitization if possible, or we do it here.
            # Original code: title_clean = title.replace('<b>', '').replace('</b>', '')
            # The model `Article` should ideally have clean title.
            # Let's assume the adapter cleans it or we do it here. 
            # The `Article` model comes from `ICyberLeninkaPort.search`.
            # Let's assume `ICyberLeninkaPort` returns clean data.
            
            # Download PDF
            # Note: `download_pdf` in port takes `link`, `folder_path`, `filename`.
            self.cyberleninka.download_pdf(article.link, folder_path, filename)
            
            # Process with AI
            # We need the full path to the PDF.
            pdf_path = folder_path / filename
            
            # Extract text (using storage port which wraps pdf parser)
            text = self.storage.extract_text_from_pdf(pdf_path)
            
            if text:
                # AI Analysis
                analysis = self.ai.analyze_text(text, article.title)
                annotation = self.ai.create_annotation(text, article.title)
                summary = self.ai.create_summary(text, article.title)
                
                base_name = pdf_path.stem
                if analysis:
                    self.storage.save_text_file(folder_path / f"{base_name}_анализ.txt", analysis)
                if annotation:
                    self.storage.save_text_file(folder_path / f"{base_name}_аннотация.txt", annotation)
                if summary:
                    self.storage.save_text_file(folder_path / f"{base_name}_пересказ.txt", summary)
        
        return "парсинг выполнен"
        
        return "парсинг выполнен" # Original return string

    async def clear_files(self) -> int:
        return self.storage.clear_all()

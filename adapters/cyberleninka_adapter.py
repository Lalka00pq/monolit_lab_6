import requests
import os
from typing import List
from core.ports import ICyberLeninkaPort
from core.models import Article
from modules.config import parser_config

class CyberLeninkaAdapter(ICyberLeninkaPort):
    def search(self, query: str, start_from: int, items_per_page: int) -> List[Article]:
        payload = {
            "from": start_from,
            "mode": "articles",
            "q": query,
            "size": items_per_page
        }
        print(f"Отправка запроса: {payload}")
        try:
            response = requests.post(
                parser_config.PARSE_URL, headers=parser_config.HEADERS, json=payload)
            response.raise_for_status()
            data = response.json()
            
            articles = []
            if data and data.get('articles'):
                for item in data.get('articles', []):
                    title = item.get('name', 'N/A').replace('<b>', '').replace('</b>', '')
                    annotation = item.get('annotation', 'N/A').replace('<b>', '').replace('</b>', '')
                    link = item.get('link', 'N/A')
                    articles.append(Article(title=title, annotation=annotation, link=link))
            return articles
            
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе: {e}")
            return []

    def download_pdf(self, link: str, folder_path: str, filename: str) -> str:
        # Note: Original code made two requests? 
        # pdf_response = requests.get(f'{parser_config.SITE_URL}{link}/pdf', ...)
        # print('Запрос отправлен')
        # ...
        # pdf_response = requests.get(f'{parser_config.SITE_URL}{link}/pdf', ...)
        # with open(file, 'wb') as f: ...
        
        # I will implement it cleanly with one request or as needed.
        # The original code had a duplicate request, likely a mistake or needed for cookie/session?
        # I'll stick to one request for now, or copy the "double tap" if it was intentional (unlikely).
        # Actually, let's just do one.
        
        url = f'{parser_config.SITE_URL}{link}/pdf'
        print(f"Downloading PDF from {url}")
        try:
            response = requests.get(url, headers=parser_config.HEADERS)
            response.raise_for_status()
            
            file_path = folder_path / filename
            with open(file_path, 'wb') as f:
                f.write(response.content)
            return str(file_path)
        except Exception as e:
            print(f"Error downloading PDF: {e}")
            return ""

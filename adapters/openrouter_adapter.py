from typing import Optional
from core.ports import IAiAssistantPort
from modules.openrouter_client import analyze_article, create_annotation, create_summary

class OpenRouterAdapter(IAiAssistantPort):
    def analyze_text(self, text: str, title: str) -> Optional[str]:
        return analyze_article(text, title)

    def create_annotation(self, text: str, title: str) -> Optional[str]:
        return create_annotation(text, title)

    def create_summary(self, text: str, title: str) -> Optional[str]:
        return create_summary(text, title)

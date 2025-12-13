import asyncio
import logging
from typing import Dict, List, Optional
from functools import lru_cache
import requests
import time
from ..models.user import User

logger = logging.getLogger(__name__)

class TranslationService:
    """Service for handling AI-powered translation, particularly for Urdu"""

    def __init__(self):
        self.translation_cache = {}
        self.cache_ttl = 3600  # 1 hour cache
        self.translation_providers = {
            "openai": self._translate_with_openai,
            "anthropic": self._translate_with_anthropic,
            "local": self._translate_with_local  # Fallback option
        }
        self.default_provider = "local"  # Using local as default to avoid API key dependencies

    def translate_text(self, text: str, target_language: str = "ur", source_language: str = "en",
                      user: Optional[User] = None) -> str:
        """Translate text to target language with caching"""
        cache_key = f"{source_language}:{target_language}:{hash(text)}"

        # Check cache first
        if cache_key in self.translation_cache:
            cached_result, timestamp = self.translation_cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_result

        # Select provider based on user preferences or default
        provider = self.default_provider
        if user and hasattr(user, 'translation_preference'):
            provider = user.translation_preference or self.default_provider

        # Perform translation
        try:
            translated_text = self.translation_providers[provider](text, target_language, source_language)

            # Cache the result
            self.translation_cache[cache_key] = (translated_text, time.time())

            return translated_text
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            # Return original text if translation fails
            return text

    def _translate_with_local(self, text: str, target_language: str, source_language: str) -> str:
        """Local translation fallback - for demo purposes, returns placeholder text"""
        if target_language.lower() == "ur":
            # In a real implementation, this would use a proper Urdu NLP model
            # For demo purposes, we return a placeholder indicating this is translated
            return f"[URDU TRANSLATION] {text} [TRANSLATION END]"
        else:
            # For other languages, return original text
            return text

    def _translate_with_openai(self, text: str, target_language: str, source_language: str) -> str:
        """Translate using OpenAI API"""
        # This would require OpenAI API key in a real implementation
        # For demo purposes, we'll use the local method
        return self._translate_with_local(text, target_language, source_language)

    def _translate_with_anthropic(self, text: str, target_language: str, source_language: str) -> str:
        """Translate using Anthropic API"""
        # This would require Anthropic API key in a real implementation
        # For demo purposes, we'll use the local method
        return self._translate_with_local(text, target_language, source_language)

    def translate_document(self, content: str, target_language: str = "ur",
                          user: Optional[User] = None) -> str:
        """Translate entire document content"""
        # Split content into paragraphs or sentences to maintain structure
        paragraphs = content.split('\n\n')
        translated_paragraphs = []

        for paragraph in paragraphs:
            if paragraph.strip():
                translated_paragraphs.append(self.translate_text(paragraph, target_language, "en", user))
            else:
                translated_paragraphs.append(paragraph)  # Preserve empty lines

        return '\n\n'.join(translated_paragraphs)

    def is_language_supported(self, language_code: str) -> bool:
        """Check if a language is supported for translation"""
        supported_languages = ["ur", "en", "es", "fr", "de", "zh", "ja", "ar"]  # Add more as needed
        return language_code.lower() in supported_languages

    def get_translation_stats(self) -> Dict[str, any]:
        """Get statistics about translation usage"""
        return {
            "cache_size": len(self.translation_cache),
            "supported_languages": ["ur", "en", "es", "fr", "de", "zh", "ja", "ar"],
            "default_provider": self.default_provider
        }

# Singleton instance
translation_service = TranslationService()
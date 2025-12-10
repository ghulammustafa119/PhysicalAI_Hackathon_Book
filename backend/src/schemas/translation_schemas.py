from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum

class TranslationStatus(str, Enum):
    draft = "draft"
    reviewed = "reviewed"
    published = "published"

class LanguageCode(str, Enum):
    en = "en"
    ur = "ur"

class TranslationCreate(BaseModel):
    content_id: str
    language_code: LanguageCode
    original_content: str
    translated_content: Optional[str] = None
    status: TranslationStatus = TranslationStatus.draft

class TranslationUpdate(BaseModel):
    translated_content: Optional[str] = None
    status: Optional[TranslationStatus] = None
    original_content: Optional[str] = None

class TranslationResponse(BaseModel):
    id: int
    content_id: str
    language_code: str
    original_content: str
    translated_content: Optional[str]
    status: str
    created_at: str
    updated_at: str

class GlossaryCreate(BaseModel):
    english_term: str
    urdu_translation: str
    category: str = "general"
    approved: bool = False
    notes: Optional[str] = None

class GlossaryUpdate(BaseModel):
    urdu_translation: Optional[str] = None
    category: Optional[str] = None
    approved: Optional[bool] = None
    notes: Optional[str] = None

class GlossaryResponse(BaseModel):
    id: int
    english_term: str
    urdu_translation: str
    category: str
    approved: bool
    notes: Optional[str]
    created_at: str
    updated_at: str
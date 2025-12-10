from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json
import redis

from backend.src.models.translation_models import Translation, Glossary
from backend.src.models.database import get_db
from backend.src.schemas.translation_schemas import (
    TranslationCreate, TranslationUpdate, TranslationResponse,
    GlossaryCreate, GlossaryUpdate, GlossaryResponse
)
from backend.src.api.error_handlers import setup_error_handlers, TranslationException, TranslationNotFoundException

# Initialize FastAPI app
app = FastAPI(title="Urdu Translation System API", version="1.0.0")

# Setup error handlers
setup_error_handlers(app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Redis for caching
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

@app.get("/")
def read_root():
    return {"message": "Urdu Translation System API"}

# Translation Endpoints
@app.get("/api/translations/{content_id}/{language_code}", response_model=TranslationResponse)
def get_translation(content_id: str, language_code: str, db: Session = Depends(get_db)):
    """
    Retrieve a translation by content ID and language code
    """
    # Check cache first
    cache_key = f"translation:{content_id}:{language_code}"
    cached_result = redis_client.get(cache_key)

    if cached_result:
        return json.loads(cached_result)

    # Query database
    translation = db.query(Translation).filter(
        Translation.content_id == content_id,
        Translation.language_code == language_code
    ).first()

    if not translation:
        # If Urdu translation not found, return English as fallback
        if language_code == "ur":
            fallback_translation = db.query(Translation).filter(
                Translation.content_id == content_id,
                Translation.language_code == "en"
            ).first()
            if fallback_translation:
                # Cache and return fallback
                result = {
                    "id": fallback_translation.id,
                    "content_id": fallback_translation.content_id,
                    "language_code": fallback_translation.language_code,
                    "original_content": fallback_translation.original_content,
                    "translated_content": fallback_translation.original_content,
                    "status": fallback_translation.status,
                    "created_at": fallback_translation.created_at.isoformat(),
                    "updated_at": fallback_translation.updated_at.isoformat()
                }
                redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour
                return result

        raise TranslationNotFoundException(f"Translation not found for content_id: {content_id} and language_code: {language_code}")

    # Prepare response
    result = {
        "id": translation.id,
        "content_id": translation.content_id,
        "language_code": translation.language_code,
        "original_content": translation.original_content,
        "translated_content": translation.translated_content or translation.original_content,
        "status": translation.status,
        "created_at": translation.created_at.isoformat(),
        "updated_at": translation.updated_at.isoformat()
    }

    # Cache the result
    redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour

    return result

@app.post("/api/translations", response_model=TranslationResponse)
def create_translation(translation_data: TranslationCreate, db: Session = Depends(get_db)):
    """
    Create a new translation
    """
    # Check if translation already exists
    existing = db.query(Translation).filter(
        Translation.content_id == translation_data.content_id,
        Translation.language_code == translation_data.language_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Translation already exists for this content and language"
        )

    # Create new translation
    db_translation = Translation(
        content_id=translation_data.content_id,
        language_code=translation_data.language_code,
        original_content=translation_data.original_content,
        translated_content=translation_data.translated_content,
        status=translation_data.status
    )

    db.add(db_translation)
    db.commit()
    db.refresh(db_translation)

    # Invalidate cache for this content
    cache_pattern = f"translation:{translation_data.content_id}:*"
    redis_client.delete(*redis_client.keys(cache_pattern))

    return {
        "id": db_translation.id,
        "content_id": db_translation.content_id,
        "language_code": db_translation.language_code,
        "original_content": db_translation.original_content,
        "translated_content": db_translation.translated_content,
        "status": db_translation.status,
        "created_at": db_translation.created_at.isoformat(),
        "updated_at": db_translation.updated_at.isoformat()
    }

@app.put("/api/translations/{translation_id}", response_model=TranslationResponse)
def update_translation(translation_id: int, translation_update: TranslationUpdate, db: Session = Depends(get_db)):
    """
    Update an existing translation
    """
    db_translation = db.query(Translation).filter(Translation.id == translation_id).first()

    if not db_translation:
        raise HTTPException(status_code=404, detail="Translation not found")

    # Update fields if provided
    if translation_update.translated_content is not None:
        db_translation.translated_content = translation_update.translated_content
    if translation_update.status is not None:
        db_translation.status = translation_update.status
    if translation_update.original_content is not None:
        db_translation.original_content = translation_update.original_content

    db_translation.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_translation)

    # Invalidate cache for this content
    cache_pattern = f"translation:{db_translation.content_id}:*"
    redis_client.delete(*redis_client.keys(cache_pattern))

    return {
        "id": db_translation.id,
        "content_id": db_translation.content_id,
        "language_code": db_translation.language_code,
        "original_content": db_translation.original_content,
        "translated_content": db_translation.translated_content,
        "status": db_translation.status,
        "created_at": db_translation.created_at.isoformat(),
        "updated_at": db_translation.updated_at.isoformat()
    }

@app.delete("/api/translations/{translation_id}")
def delete_translation(translation_id: int, db: Session = Depends(get_db)):
    """
    Delete a translation
    """
    db_translation = db.query(Translation).filter(Translation.id == translation_id).first()

    if not db_translation:
        raise HTTPException(status_code=404, detail="Translation not found")

    # Store content_id before deletion for cache invalidation
    content_id = db_translation.content_id

    db.delete(db_translation)
    db.commit()

    # Invalidate cache for this content
    cache_pattern = f"translation:{content_id}:*"
    redis_client.delete(*redis_client.keys(cache_pattern))

    return {"message": "Translation deleted successfully"}

# Glossary Endpoints
@app.get("/api/glossary", response_model=List[GlossaryResponse])
def get_glossary(
    category: Optional[str] = None,
    approved: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get glossary terms with optional filtering
    """
    query = db.query(Glossary)

    if category:
        query = query.filter(Glossary.category == category)
    if approved is not None:
        query = query.filter(Glossary.approved == approved)

    glossary_items = query.offset(skip).limit(limit).all()

    return [
        {
            "id": item.id,
            "english_term": item.english_term,
            "urdu_translation": item.urdu_translation,
            "category": item.category,
            "approved": item.approved,
            "notes": item.notes,
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat()
        }
        for item in glossary_items
    ]

@app.post("/api/glossary", response_model=GlossaryResponse)
def create_glossary_term(glossary_data: GlossaryCreate, db: Session = Depends(get_db)):
    """
    Add a new term to the glossary
    """
    # Check if term already exists
    existing = db.query(Glossary).filter(Glossary.english_term == glossary_data.english_term).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Glossary term already exists"
        )

    db_glossary = Glossary(
        english_term=glossary_data.english_term,
        urdu_translation=glossary_data.urdu_translation,
        category=glossary_data.category,
        approved=glossary_data.approved,
        notes=glossary_data.notes
    )

    db.add(db_glossary)
    db.commit()
    db.refresh(db_glossary)

    return {
        "id": db_glossary.id,
        "english_term": db_glossary.english_term,
        "urdu_translation": db_glossary.urdu_translation,
        "category": db_glossary.category,
        "approved": db_glossary.approved,
        "notes": db_glossary.notes,
        "created_at": db_glossary.created_at.isoformat(),
        "updated_at": db_glossary.updated_at.isoformat()
    }

@app.put("/api/glossary/{glossary_id}", response_model=GlossaryResponse)
def update_glossary_term(glossary_id: int, glossary_update: GlossaryUpdate, db: Session = Depends(get_db)):
    """
    Update a glossary term
    """
    db_glossary = db.query(Glossary).filter(Glossary.id == glossary_id).first()

    if not db_glossary:
        raise HTTPException(status_code=404, detail="Glossary term not found")

    # Update fields if provided
    if glossary_update.urdu_translation is not None:
        db_glossary.urdu_translation = glossary_update.urdu_translation
    if glossary_update.category is not None:
        db_glossary.category = glossary_update.category
    if glossary_update.approved is not None:
        db_glossary.approved = glossary_update.approved
    if glossary_update.notes is not None:
        db_glossary.notes = glossary_update.notes

    db_glossary.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_glossary)

    return {
        "id": db_glossary.id,
        "english_term": db_glossary.english_term,
        "urdu_translation": db_glossary.urdu_translation,
        "category": db_glossary.category,
        "approved": db_glossary.approved,
        "notes": db_glossary.notes,
        "created_at": db_glossary.created_at.isoformat(),
        "updated_at": db_glossary.updated_at.isoformat()
    }

@app.delete("/api/glossary/{glossary_id}")
def delete_glossary_term(glossary_id: int, db: Session = Depends(get_db)):
    """
    Delete a glossary term
    """
    db_glossary = db.query(Glossary).filter(Glossary.id == glossary_id).first()

    if not db_glossary:
        raise HTTPException(status_code=404, detail="Glossary term not found")

    db.delete(db_glossary)
    db.commit()

    return {"message": "Glossary term deleted successfully"}

@app.get("/api/glossary/search/{term}")
def search_glossary(term: str, db: Session = Depends(get_db)):
    """
    Search for glossary terms by English term or Urdu translation
    """
    glossary_items = db.query(Glossary).filter(
        Glossary.english_term.contains(term) | Glossary.urdu_translation.contains(term)
    ).all()

    return [
        {
            "id": item.id,
            "english_term": item.english_term,
            "urdu_translation": item.urdu_translation,
            "category": item.category,
            "approved": item.approved,
            "notes": item.notes
        }
        for item in glossary_items
    ]
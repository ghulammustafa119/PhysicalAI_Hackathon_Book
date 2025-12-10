from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import json
import redis

from backend.src.models.personalization_models import UserProfile, UserPreference, UserProgress, ContentMetadata
from backend.src.models.database import get_db
from backend.src.schemas.personalization_schemas import (
    UserProfileCreate, UserProfileUpdate, UserProfileResponse,
    UserPreferenceCreate, UserPreferenceUpdate, UserPreferenceResponse,
    UserProgressCreate, UserProgressUpdate, UserProgressResponse,
    ContentMetadataCreate, ContentMetadataUpdate, ContentMetadataResponse,
    LearningLevel, LanguageCode
)
from .error_handlers import setup_error_handlers, PersonalizationException, UserProfileNotFoundException, UserPreferencesNotFoundException, UserProgressNotFoundException, ContentMetadataNotFoundException

# Initialize FastAPI app
app = FastAPI(title="Personalization System API", version="1.0.0")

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
    return {"message": "Personalization System API"}


# User Profile Endpoints
@app.post("/api/user/profiles", response_model=UserProfileResponse)
def create_user_profile(profile_data: UserProfileCreate, db: Session = Depends(get_db)):
    """
    Create a new user profile
    """
    # Check if profile already exists
    existing = db.query(UserProfile).filter(UserProfile.user_id == profile_data.user_id).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User profile already exists"
        )

    # Create new profile
    db_profile = UserProfile(
        user_id=profile_data.user_id,
        name=profile_data.name,
        email=profile_data.email
    )

    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)

    # Create default preferences for the user
    default_preferences = UserPreference(
        user_id=profile_data.user_id,
        learning_level="beginner",
        primary_language="en"
    )
    db.add(default_preferences)
    db.commit()

    # Create default progress for the user
    default_progress = UserProgress(
        user_id=profile_data.user_id
    )
    db.add(default_progress)
    db.commit()

    return {
        "id": db_profile.id,
        "user_id": db_profile.user_id,
        "name": db_profile.name,
        "email": db_profile.email,
        "created_at": db_profile.created_at.isoformat(),
        "updated_at": db_profile.updated_at.isoformat()
    }


@app.get("/api/user/profiles/{user_id}", response_model=UserProfileResponse)
def get_user_profile(user_id: str, db: Session = Depends(get_db)):
    """
    Retrieve a user profile by user ID
    """
    # Check cache first
    cache_key = f"profile:{user_id}"
    cached_result = redis_client.get(cache_key)

    if cached_result:
        return json.loads(cached_result)

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    if not profile:
        raise UserProfileNotFoundException(f"User profile not found for user_id: {user_id}")

    result = {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": profile.name,
        "email": profile.email,
        "created_at": profile.created_at.isoformat(),
        "updated_at": profile.updated_at.isoformat()
    }

    # Cache the result
    redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour

    return result


@app.put("/api/user/profiles/{user_id}", response_model=UserProfileResponse)
def update_user_profile(user_id: str, profile_update: UserProfileUpdate, db: Session = Depends(get_db)):
    """
    Update an existing user profile
    """
    db_profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    if not db_profile:
        raise HTTPException(status_code=404, detail="User profile not found")

    # Update fields if provided
    if profile_update.name is not None:
        db_profile.name = profile_update.name
    if profile_update.email is not None:
        db_profile.email = profile_update.email

    db_profile.updated_at = db_profile.updated_at  # This will update the timestamp

    db.commit()
    db.refresh(db_profile)

    # Invalidate cache
    cache_key = f"profile:{user_id}"
    redis_client.delete(cache_key)

    return {
        "id": db_profile.id,
        "user_id": db_profile.user_id,
        "name": db_profile.name,
        "email": db_profile.email,
        "created_at": db_profile.created_at.isoformat(),
        "updated_at": db_profile.updated_at.isoformat()
    }


# User Preference Endpoints
@app.get("/api/user/preferences/{user_id}", response_model=UserPreferenceResponse)
def get_user_preferences(user_id: str, db: Session = Depends(get_db)):
    """
    Retrieve user preferences by user ID
    """
    # Check cache first
    cache_key = f"preferences:{user_id}"
    cached_result = redis_client.get(cache_key)

    if cached_result:
        return json.loads(cached_result)

    preferences = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()

    if not preferences:
        raise UserPreferencesNotFoundException(f"User preferences not found for user_id: {user_id}")

    result = {
        "id": preferences.id,
        "user_id": preferences.user_id,
        "learning_level": preferences.learning_level,
        "primary_language": preferences.primary_language,
        "interests": preferences.interests,
        "learning_goals": preferences.learning_goals,
        "education_background": preferences.education_background,
        "preferred_learning_style": preferences.preferred_learning_style,
        "time_commitment": preferences.time_commitment,
        "progress_tracking_enabled": preferences.progress_tracking_enabled,
        "notification_preferences": preferences.notification_preferences,
        "accessibility_needs": preferences.accessibility_needs,
        "created_at": preferences.created_at.isoformat(),
        "updated_at": preferences.updated_at.isoformat()
    }

    # Cache the result
    redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour

    return result


@app.put("/api/user/preferences/{user_id}", response_model=UserPreferenceResponse)
def update_user_preferences(user_id: str, preferences_update: UserPreferenceUpdate, db: Session = Depends(get_db)):
    """
    Update user preferences
    """
    db_preferences = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()

    if not db_preferences:
        raise HTTPException(status_code=404, detail="User preferences not found")

    # Update fields if provided
    if preferences_update.learning_level is not None:
        db_preferences.learning_level = preferences_update.learning_level.value if isinstance(preferences_update.learning_level, LearningLevel) else preferences_update.learning_level
    if preferences_update.primary_language is not None:
        db_preferences.primary_language = preferences_update.primary_language.value if isinstance(preferences_update.primary_language, LanguageCode) else preferences_update.primary_language
    if preferences_update.interests is not None:
        db_preferences.interests = preferences_update.interests
    if preferences_update.learning_goals is not None:
        db_preferences.learning_goals = preferences_update.learning_goals
    if preferences_update.education_background is not None:
        db_preferences.education_background = preferences_update.education_background
    if preferences_update.preferred_learning_style is not None:
        db_preferences.preferred_learning_style = [style.value if isinstance(style, LearningStyle) else style for style in preferences_update.preferred_learning_style] if preferences_update.preferred_learning_style else []
    if preferences_update.time_commitment is not None:
        db_preferences.time_commitment = preferences_update.time_commitment
    if preferences_update.progress_tracking_enabled is not None:
        db_preferences.progress_tracking_enabled = preferences_update.progress_tracking_enabled
    if preferences_update.notification_preferences is not None:
        db_preferences.notification_preferences = preferences_update.notification_preferences
    if preferences_update.accessibility_needs is not None:
        db_preferences.accessibility_needs = preferences_update.accessibility_needs

    db_preferences.updated_at = db_preferences.updated_at  # This will update the timestamp

    db.commit()
    db.refresh(db_preferences)

    # Invalidate cache
    cache_key = f"preferences:{user_id}"
    redis_client.delete(cache_key)

    return {
        "id": db_preferences.id,
        "user_id": db_preferences.user_id,
        "learning_level": db_preferences.learning_level,
        "primary_language": db_preferences.primary_language,
        "interests": db_preferences.interests,
        "learning_goals": db_preferences.learning_goals,
        "education_background": db_preferences.education_background,
        "preferred_learning_style": db_preferences.preferred_learning_style,
        "time_commitment": db_preferences.time_commitment,
        "progress_tracking_enabled": db_preferences.progress_tracking_enabled,
        "notification_preferences": db_preferences.notification_preferences,
        "accessibility_needs": db_preferences.accessibility_needs,
        "created_at": db_preferences.created_at.isoformat(),
        "updated_at": db_preferences.updated_at.isoformat()
    }


# User Progress Endpoints
@app.get("/api/user/progress/{user_id}", response_model=UserProgressResponse)
def get_user_progress(user_id: str, db: Session = Depends(get_db)):
    """
    Retrieve user progress by user ID
    """
    # Check cache first
    cache_key = f"progress:{user_id}"
    cached_result = redis_client.get(cache_key)

    if cached_result:
        return json.loads(cached_result)

    progress = db.query(UserProgress).filter(UserProgress.user_id == user_id).first()

    if not progress:
        raise UserProgressNotFoundException(f"User progress not found for user_id: {user_id}")

    result = {
        "id": progress.id,
        "user_id": progress.user_id,
        "completed_chapters": progress.completed_chapters,
        "current_path": progress.current_path,
        "last_accessed": progress.last_accessed.isoformat() if progress.last_accessed else None,
        "engagement_score": progress.engagement_score,
        "created_at": progress.created_at.isoformat(),
        "updated_at": progress.updated_at.isoformat()
    }

    # Cache the result
    redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour

    return result


@app.put("/api/user/progress/{user_id}", response_model=UserProgressResponse)
def update_user_progress(user_id: str, progress_update: UserProgressUpdate, db: Session = Depends(get_db)):
    """
    Update user progress
    """
    db_progress = db.query(UserProgress).filter(UserProgress.user_id == user_id).first()

    if not db_progress:
        raise HTTPException(status_code=404, detail="User progress not found")

    # Update fields if provided
    if progress_update.completed_chapters is not None:
        db_progress.completed_chapters = progress_update.completed_chapters
    if progress_update.current_path is not None:
        db_progress.current_path = progress_update.current_path
    if progress_update.engagement_score is not None:
        db_progress.engagement_score = progress_update.engagement_score

    # Update last accessed timestamp
    db_progress.last_accessed = db_progress.updated_at  # This will be the current time

    db.commit()
    db.refresh(db_progress)

    # Invalidate cache
    cache_key = f"progress:{user_id}"
    redis_client.delete(cache_key)

    return {
        "id": db_progress.id,
        "user_id": db_progress.user_id,
        "completed_chapters": db_progress.completed_chapters,
        "current_path": db_progress.current_path,
        "last_accessed": db_progress.last_accessed.isoformat() if db_progress.last_accessed else None,
        "engagement_score": db_progress.engagement_score,
        "created_at": db_progress.created_at.isoformat(),
        "updated_at": db_progress.updated_at.isoformat()
    }


# Content Metadata Endpoints
@app.get("/api/content/metadata/{content_id}", response_model=ContentMetadataResponse)
def get_content_metadata(content_id: str, db: Session = Depends(get_db)):
    """
    Retrieve content metadata by content ID
    """
    # Check cache first
    cache_key = f"content_metadata:{content_id}"
    cached_result = redis_client.get(cache_key)

    if cached_result:
        return json.loads(cached_result)

    content = db.query(ContentMetadata).filter(ContentMetadata.content_id == content_id).first()

    if not content:
        raise ContentMetadataNotFoundException(f"Content metadata not found for content_id: {content_id}")

    result = {
        "id": content.id,
        "content_id": content.content_id,
        "title": content.title,
        "level": content.level,
        "topics": content.topics,
        "prerequisites": content.prerequisites,
        "language": content.language,
        "learning_styles": content.learning_styles,
        "estimated_time": content.estimated_time,
        "difficulty": content.difficulty,
        "target_audience": content.target_audience,
        "created_at": content.created_at.isoformat(),
        "updated_at": content.updated_at.isoformat()
    }

    # Cache the result
    redis_client.setex(cache_key, 3600, json.dumps(result))  # Cache for 1 hour

    return result


@app.post("/api/content/metadata", response_model=ContentMetadataResponse)
def create_content_metadata(metadata_data: ContentMetadataCreate, db: Session = Depends(get_db)):
    """
    Create content metadata
    """
    # Check if metadata already exists
    existing = db.query(ContentMetadata).filter(ContentMetadata.content_id == metadata_data.content_id).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Content metadata already exists for this content ID"
        )

    # Create new metadata
    db_metadata = ContentMetadata(
        content_id=metadata_data.content_id,
        title=metadata_data.title,
        level=metadata_data.level.value if isinstance(metadata_data.level, LearningLevel) else metadata_data.level,
        topics=metadata_data.topics,
        prerequisites=metadata_data.prerequisites,
        language=metadata_data.language.value if isinstance(metadata_data.language, LanguageCode) else metadata_data.language,
        learning_styles=[style.value if isinstance(style, LearningStyle) else style for style in metadata_data.learning_styles] if metadata_data.learning_styles else [],
        estimated_time=metadata_data.estimated_time,
        difficulty=metadata_data.difficulty,
        target_audience=metadata_data.target_audience
    )

    db.add(db_metadata)
    db.commit()
    db.refresh(db_metadata)

    return {
        "id": db_metadata.id,
        "content_id": db_metadata.content_id,
        "title": db_metadata.title,
        "level": db_metadata.level,
        "topics": db_metadata.topics,
        "prerequisites": db_metadata.prerequisites,
        "language": db_metadata.language,
        "learning_styles": db_metadata.learning_styles,
        "estimated_time": db_metadata.estimated_time,
        "difficulty": db_metadata.difficulty,
        "target_audience": db_metadata.target_audience,
        "created_at": db_metadata.created_at.isoformat(),
        "updated_at": db_metadata.updated_at.isoformat()
    }


@app.put("/api/content/metadata/{content_id}", response_model=ContentMetadataResponse)
def update_content_metadata(content_id: str, metadata_update: ContentMetadataUpdate, db: Session = Depends(get_db)):
    """
    Update content metadata
    """
    db_metadata = db.query(ContentMetadata).filter(ContentMetadata.content_id == content_id).first()

    if not db_metadata:
        raise HTTPException(status_code=404, detail="Content metadata not found")

    # Update fields if provided
    if metadata_update.title is not None:
        db_metadata.title = metadata_update.title
    if metadata_update.level is not None:
        db_metadata.level = metadata_update.level.value if isinstance(metadata_update.level, LearningLevel) else metadata_update.level
    if metadata_update.topics is not None:
        db_metadata.topics = metadata_update.topics
    if metadata_update.prerequisites is not None:
        db_metadata.prerequisites = metadata_update.prerequisites
    if metadata_update.language is not None:
        db_metadata.language = metadata_update.language.value if isinstance(metadata_update.language, LanguageCode) else metadata_update.language
    if metadata_update.learning_styles is not None:
        db_metadata.learning_styles = [style.value if isinstance(style, LearningStyle) else style for style in metadata_update.learning_styles] if metadata_update.learning_styles else []
    if metadata_update.estimated_time is not None:
        db_metadata.estimated_time = metadata_update.estimated_time
    if metadata_update.difficulty is not None:
        db_metadata.difficulty = metadata_update.difficulty
    if metadata_update.target_audience is not None:
        db_metadata.target_audience = metadata_update.target_audience

    db.commit()
    db.refresh(db_metadata)

    # Invalidate cache
    cache_key = f"content_metadata:{content_id}"
    redis_client.delete(cache_key)

    return {
        "id": db_metadata.id,
        "content_id": db_metadata.content_id,
        "title": db_metadata.title,
        "level": db_metadata.level,
        "topics": db_metadata.topics,
        "prerequisites": db_metadata.prerequisites,
        "language": db_metadata.language,
        "learning_styles": db_metadata.learning_styles,
        "estimated_time": db_metadata.estimated_time,
        "difficulty": db_metadata.difficulty,
        "target_audience": db_metadata.target_audience,
        "created_at": db_metadata.created_at.isoformat(),
        "updated_at": db_metadata.updated_at.isoformat()
    }


@app.delete("/api/content/metadata/{content_id}")
def delete_content_metadata(content_id: str, db: Session = Depends(get_db)):
    """
    Delete content metadata
    """
    db_metadata = db.query(ContentMetadata).filter(ContentMetadata.content_id == content_id).first()

    if not db_metadata:
        raise HTTPException(status_code=404, detail="Content metadata not found")

    db.delete(db_metadata)
    db.commit()

    # Invalidate cache
    cache_key = f"content_metadata:{content_id}"
    redis_client.delete(cache_key)

    return {"message": "Content metadata deleted successfully"}


# Personalized Content Retrieval
@app.post("/api/content/personalized")
def get_personalized_content(user_id: str, content_types: Optional[List[str]] = None, db: Session = Depends(get_db)):
    """
    Retrieve personalized content based on user profile and preferences
    """
    # Get user profile and preferences
    user_preferences = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
    if not user_preferences:
        raise UserPreferencesNotFoundException(f"User preferences not found for user_id: {user_id}")

    # Build query based on user preferences
    query = db.query(ContentMetadata)

    # Filter by user's learning level
    if user_preferences.learning_level:
        # For now, we'll include content at or below the user's level
        level_order = {"beginner": 0, "intermediate": 1, "advanced": 2, "expert": 3}
        current_level_index = level_order.get(user_preferences.learning_level, 0)
        levels = [level for level, idx in level_order.items() if idx <= current_level_index]
        query = query.filter(ContentMetadata.level.in_(levels))

    # Filter by user's interests
    if user_preferences.interests:
        # This is a simplified approach - in a real system, you'd want more sophisticated matching
        query = query.filter(ContentMetadata.topics.overlap(user_preferences.interests))

    # Filter by language preference
    query = query.filter(ContentMetadata.language == user_preferences.primary_language)

    # Apply content type filter if provided
    if content_types:
        # Assuming content types are stored in target_audience
        query = query.filter(ContentMetadata.target_audience.overlap(content_types))

    # Get matching content
    matching_content = query.all()

    # Convert to response format
    result = [
        {
            "id": content.id,
            "content_id": content.content_id,
            "title": content.title,
            "level": content.level,
            "topics": content.topics,
            "prerequisites": content.prerequisites,
            "language": content.language,
            "learning_styles": content.learning_styles,
            "estimated_time": content.estimated_time,
            "difficulty": content.difficulty,
            "target_audience": content.target_audience
        }
        for content in matching_content
    ]

    return {"personalized_content": result, "user_id": user_id}
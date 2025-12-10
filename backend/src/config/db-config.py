"""
Configuration module for Neon Postgres database
"""

import os
from typing import Optional


class DatabaseConfig:
    """Configuration class for Postgres database settings"""

    # Database connection settings
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
    DATABASE_POOL_MIN: int = int(os.getenv("DATABASE_POOL_MIN", "1"))
    DATABASE_POOL_MAX: int = int(os.getenv("DATABASE_POOL_MAX", "10"))
    DATABASE_SSL_MODE: str = os.getenv("DATABASE_SSL_MODE", "require")

    # Additional connection settings
    DATABASE_ECHO: bool = os.getenv("DATABASE_ECHO", "false").lower() == "true"
    DATABASE_POOL_TIMEOUT: int = int(os.getenv("DATABASE_POOL_TIMEOUT", "30"))
    DATABASE_POOL_RECYCLE: int = int(os.getenv("DATABASE_POOL_RECYCLE", "3600"))

    @classmethod
    def get_database_url(cls) -> str:
        """Get the database URL, with SSL mode appended if using Postgres"""
        db_url = cls.DATABASE_URL
        if db_url and "postgresql" in db_url and cls.DATABASE_SSL_MODE:
            # Add SSL mode to the connection string if not already present
            if "sslmode=" not in db_url:
                separator = "&" if "?" in db_url else "?"
                db_url = f"{db_url}{separator}sslmode={cls.DATABASE_SSL_MODE}"
        return db_url

    @classmethod
    def get_pool_settings(cls) -> dict:
        """Get connection pool settings"""
        return {
            "pool_size": cls.DATABASE_POOL_MIN,
            "max_overflow": cls.DATABASE_POOL_MAX - cls.DATABASE_POOL_MIN,
            "pool_timeout": cls.DATABASE_POOL_TIMEOUT,
            "pool_recycle": cls.DATABASE_POOL_RECYCLE,
        }
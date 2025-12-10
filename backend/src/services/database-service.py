"""
Database service for Neon Postgres connection management
"""

import logging
from typing import Optional, Generator
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from src.config.db-config import DatabaseConfig


class DatabaseService:
    """
    Service class for managing Neon Postgres database connections
    """

    def __init__(self):
        self.config = DatabaseConfig()
        self.engine = self._create_engine()
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        self._validate_connection()

    def _create_engine(self):
        """
        Create SQLAlchemy engine with Neon Postgres configuration
        """
        database_url = self.config.get_database_url()
        pool_settings = self.config.get_pool_settings()

        if not database_url:
            raise ValueError("DATABASE_URL environment variable is required")

        # Create engine with appropriate settings for Neon Postgres
        engine = create_engine(
            database_url,
            echo=self.config.DATABASE_ECHO,
            **pool_settings
        )

        return engine

    def _validate_connection(self) -> bool:
        """
        Validate the database connection
        """
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                logging.info("Successfully connected to Neon Postgres database")
                return True
        except SQLAlchemyError as e:
            logging.error(f"Failed to connect to database: {e}")
            return False

    def get_session(self) -> Session:
        """
        Get a database session
        """
        return self.SessionLocal()

    @contextmanager
    def get_db_session(self) -> Generator[Session, None, None]:
        """
        Context manager for database sessions
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logging.error(f"Database error: {e}")
            raise
        finally:
            session.close()

    def run_health_check(self) -> bool:
        """
        Perform a health check on the database connection
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                return True
        except SQLAlchemyError:
            return False

    def get_connection_stats(self) -> dict:
        """
        Get connection pool statistics
        """
        # Get pool stats from the engine
        pool = self.engine.pool
        return {
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "size": pool.size(),
            "connections_active": getattr(pool, '_connections', 0)
        }


# Singleton instance
database_service = DatabaseService()
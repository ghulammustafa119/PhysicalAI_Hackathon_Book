#!/usr/bin/env python3
"""
Script to run database migrations
"""

import subprocess
import sys
import os
from src.config.db-config import DatabaseConfig
from src.utils.env-validator import env_validator


def run_migrations():
    """
    Run database migrations using Alembic
    """
    # Validate environment variables first
    print("Validating environment variables...")
    env_validator.print_env_status()

    # Check if DATABASE_URL is set
    if not DatabaseConfig.DATABASE_URL:
        print("Error: DATABASE_URL environment variable is not set")
        sys.exit(1)

    print(f"Running migrations for database: {DatabaseConfig.DATABASE_URL}")

    try:
        # Run alembic upgrade to head (apply all pending migrations)
        result = subprocess.run([
            "alembic", "upgrade", "head"
        ], cwd=".", capture_output=True, text=True)

        if result.returncode == 0:
            print("Migrations applied successfully!")
            print(result.stdout)
        else:
            print("Error applying migrations:")
            print(result.stderr)
            sys.exit(1)

    except FileNotFoundError:
        print("Error: Alembic is not installed or not in PATH")
        print("Please install Alembic: pip install alembic")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error running migrations: {e}")
        sys.exit(1)


def create_initial_migration():
    """
    Create an initial migration for the current models
    """
    print("Creating initial migration...")

    try:
        # Run alembic revision to create an initial migration
        result = subprocess.run([
            "alembic", "revision", "--autogenerate", "-m", "Initial migration"
        ], cwd=".", capture_output=True, text=True)

        if result.returncode == 0:
            print("Initial migration created successfully!")
            print(result.stdout)
        else:
            print("Error creating initial migration:")
            print(result.stderr)
            sys.exit(1)

    except FileNotFoundError:
        print("Error: Alembic is not installed or not in PATH")
        print("Please install Alembic: pip install alembic")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error creating initial migration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "create":
        create_initial_migration()
    else:
        run_migrations()
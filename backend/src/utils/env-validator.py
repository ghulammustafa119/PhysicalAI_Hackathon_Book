"""
Environment variable validation utility
"""

import os
import sys
import logging
from typing import List, Dict, Any


class EnvValidator:
    """
    Utility class to validate environment variables
    """

    def __init__(self):
        self.required_vars = [
            'DATABASE_URL',
        ]
        self.optional_vars = [
            'QDRANT_URL',
            'QDRANT_API_KEY',
            'QDRANT_COLLECTION_NAME',
            'QDRANT_VECTOR_SIZE',
            'DATABASE_POOL_MIN',
            'DATABASE_POOL_MAX',
            'DATABASE_SSL_MODE',
            'LOG_LEVEL',
            'DEBUG'
        ]

    def validate_required_vars(self) -> Dict[str, Any]:
        """
        Validate that all required environment variables are set
        """
        missing_vars = []
        for var in self.required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            logging.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            return {
                "valid": False,
                "missing_required": missing_vars,
                "message": f"Missing required environment variables: {', '.join(missing_vars)}"
            }

        return {
            "valid": True,
            "missing_required": [],
            "message": "All required environment variables are present"
        }

    def validate_all_vars(self) -> Dict[str, Any]:
        """
        Validate all environment variables (required and optional)
        """
        result = self.validate_required_vars()

        # Check for optional variables that are missing
        missing_optional = []
        for var in self.optional_vars:
            if not os.getenv(var):
                missing_optional.append(var)

        result["missing_optional"] = missing_optional
        result["all_vars_present"] = len(missing_optional) == 0

        if missing_optional:
            logging.warning(f"Missing optional environment variables: {', '.join(missing_optional)}")

        return result

    def print_env_status(self):
        """
        Print the status of environment variables to console
        """
        result = self.validate_all_vars()

        print("Environment Variable Validation Report")
        print("=" * 40)
        print(f"Required vars validation: {'PASS' if result['valid'] else 'FAIL'}")

        if result['missing_required']:
            print(f"Missing required: {', '.join(result['missing_required'])}")

        if result['missing_optional']:
            print(f"Missing optional: {', '.join(result['missing_optional'])}")

        print("=" * 40)

        if not result['valid']:
            print("ERROR: Required environment variables are missing. Exiting.")
            sys.exit(1)


# Singleton instance
env_validator = EnvValidator()
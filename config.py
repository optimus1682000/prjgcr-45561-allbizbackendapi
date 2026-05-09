"""
Configuration management for vending machine application
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration"""
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
    # Google Cloud SQL Configuration
    GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "your-project-id")
    CLOUD_SQL_REGION = os.getenv("CLOUD_SQL_REGION", "us-central1")
    CLOUD_SQL_INSTANCE = os.getenv("CLOUD_SQL_INSTANCE", "vending-machine-db")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "vending_machine_db")
    DATABASE_USER = os.getenv("DATABASE_USER", "postgres")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "password")
    USE_IAM_AUTH = os.getenv("USE_IAM_AUTH", "false").lower() == "true"
    
    # SQLAlchemy Configuration
    SQLALCHEMY_ECHO = True
    SQLALCHEMY_POOL_SIZE = 5
    SQLALCHEMY_MAX_OVERFLOW = 10


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # Google Cloud SQL Configuration
    GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
    CLOUD_SQL_REGION = os.getenv("CLOUD_SQL_REGION")
    CLOUD_SQL_INSTANCE = os.getenv("CLOUD_SQL_INSTANCE")
    DATABASE_NAME = os.getenv("DATABASE_NAME")
    DATABASE_USER = os.getenv("DATABASE_USER")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD")
    USE_IAM_AUTH = os.getenv("USE_IAM_AUTH", "false").lower() == "true"
    
    # SQLAlchemy Configuration
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_POOL_SIZE = 20
    SQLALCHEMY_MAX_OVERFLOW = 20


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    
    # Use SQLite for testing
    DATABASE_URL = "sqlite:///:memory:"


def get_config(env: Optional[str] = None) -> Config:
    """Get configuration based on environment"""
    if env is None:
        env = os.getenv("ENVIRONMENT", "development")
    
    configs = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig,
    }
    
    return configs.get(env, DevelopmentConfig)()

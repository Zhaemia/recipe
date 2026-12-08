import os
class Config:
    DATABASE_PATH = "database.db"
    DEBUG = False
    JWT_SECRET = None  # will be overridden by env in subclasses


class DevelopmentConfig(Config):
    DATABASE_PATH = os.getenv("DATABASE_PATH", "dev.db")
    DEBUG = os.getenv("DEBUG", "1") == "1"
    JWT_SECRET = os.getenv("JWT_SECRET")
    
class TestingConfig(Config):
    DATABASE_PATH = "test.db"
    DEBUG = False
    JWT_SECRET = os.getenv("JWT_SECRET")


class ProductionConfig(Config):
    DATABASE_PATH = "prod.db"
    DEBUG = False
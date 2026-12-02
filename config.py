class Config:
    # Shared defaults go here
    DATABASE_PATH = "database.db"
    DEBUG = False


class DevelopmentConfig(Config):
    DATABASE_PATH = "dev.db"
    DEBUG = True


class TestingConfig(Config):
    DATABASE_PATH = "test.db"
    DEBUG = False


class ProductionConfig(Config):
    DATABASE_PATH = "prod.db"
    DEBUG = False
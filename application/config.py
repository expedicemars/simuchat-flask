class Config:
    SECRET_KEY = "sprcha-je-jen-ochoceny-vodopad"
    SQLALCHEMY_DATABASE_URI = "sqlite:///message_database.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 280
    }
    ADMIN_PASSWORD = "hroch314"
    TEMPLATES_AUTO_RELOAD = True
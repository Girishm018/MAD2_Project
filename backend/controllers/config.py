class Config:
    SECRET_KEY = "super-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///your_database.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECURITY_PASSWORD_SALT = "super-password-salt"
    SECURITY_TOKEN_AUTHENTICATION_HEADER = "Authentication-Token"
    SECURITY_PASSWORD_HASH = "pbkdf2_sha512"

    # ------------------
    # Redis Cache Config
    # ------------------
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = "redis://127.0.0.1:6379/0"
    CACHE_DEFAULT_TIMEOUT = 60

    # ------------------
    # Celery + Redis Config
    # ------------------
    CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
    CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/0"
    CELERY_TIMEZONE = "Asia/Kolkata"
    CELERY_ENABLE_UTC = False

    # ------------------
    # SMTP (MailHog) Config
    # ------------------
    MAIL_SERVER = "127.0.0.1"
    MAIL_PORT = 1025
    MAIL_USE_TLS = False
    MAIL_USERNAME = ""
    MAIL_PASSWORD = ""
    MAIL_DEFAULT_SENDER = "hms-noreply@localhost"

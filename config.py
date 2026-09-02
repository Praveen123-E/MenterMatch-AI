import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mentor-match-ai-secret-key-2026-supersecure')
    
    # Upload folder for profile pictures
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

    # Database Configuration
    DB_TYPE = os.environ.get('DB_TYPE', 'mysql').lower()
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_NAME = os.environ.get('DB_NAME', 'mentormentee')

    # Construct SQLAlchemy Database URI using mysql-connector-python with URL encoded password
    if DB_TYPE == 'mysql':
        encoded_password = quote_plus(DB_PASSWORD)
        SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'mentor_match.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Gmail SMTP Email Configuration (Phase 3 Notification Engine)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'praveenkumar45304@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'gahp bqir kpcz qzaw')  # 16-character Google App Password
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'praveenkumar45304@gmail.com')
    
    # Dump/Target recipient for booking request, accept, and reject alerts
    NOTIFICATION_DUMP_EMAIL = os.environ.get('NOTIFICATION_DUMP_EMAIL', 'praveenkumar45304@gmail.com')

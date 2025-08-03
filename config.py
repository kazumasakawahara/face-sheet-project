"""
設定ファイル
"""
import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    """基本設定"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f'sqlite:///{os.path.join(basedir, "database", "facesheet.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # セキュリティ設定
    WTF_CSRF_ENABLED = True
    
    # ファイルアップロード設定
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # セッション設定
    PERMANENT_SESSION_LIFETIME = 3600  # 1時間

class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG = True

class ProductionConfig(Config):
    """本番環境設定"""
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
import os

class Config:
    # URL базы данных
    DB_URL = os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///./data/ads.db')
    
    # Режим отладки
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Настройки сервера
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Секретный ключ
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

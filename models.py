from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from passlib.hash import bcrypt
from config import Config

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    
    # Связь с объявлениями
    ads = relationship('Ad', back_populates='owner', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Хеширование пароля"""
        self.password_hash = bcrypt.hash(password)
    
    def check_password(self, password):
        """Проверка пароля"""
        return bcrypt.verify(password, self.password_hash)
    
    def to_dict(self):
        """Преобразование в словарь для JSON"""
        return {
            'id': self.id,
            'email': self.email
        }

class Ad(Base):
    __tablename__ = 'ads'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Связь с пользователем
    owner = relationship('User', back_populates='ads')
    
    def to_dict(self):
        """
        Преобразование в словарь для JSON.
        """
        result = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'owner_id': self.owner_id,
            'owner': None  
        }
        
        # Если владелец загружен (через selectinload), добавляем его email
        # Проверяем, загружен ли объект owner и не вызывает ли он lazy loading
        if hasattr(self, 'owner') and self.owner is not None:
            # Проверяем, что объект owner действительно загружен
            # В SQLAlchemy это можно проверить через ._sa_instance_state
            if not self.owner._sa_instance_state.unloaded:
                result['owner'] = self.owner.email
        
        return result

class Database:
    """Класс для управления подключением к БД"""
    
    def __init__(self):
        self.engine = None
        self.async_session = None

    async def init(self):
        """Инициализация подключения к БД"""
        # Создаем движок базы данных
        self.engine = create_async_engine(Config.DB_URL, echo=Config.DEBUG)
        
        # Создаем фабрику сессий
        self.async_session = sessionmaker(
            self.engine, 
            class_=AsyncSession, 
            expire_on_commit=False
        )
        
        # Создаем таблицы (если их нет)
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            
        print("✅ База данных инициализирована")

    async def close(self):
        """Закрытие подключения к БД"""
        if self.engine:
            await self.engine.dispose()
            print("✅ Подключение к БД закрыто")

# Создаем глобальный экземпляр базы данных
db = Database()

from aiohttp import web
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models import User, Ad
from datetime import datetime
from pathlib import Path

class MainView:
    """Обработчики для главных страниц"""
    
    async def home(self, request):
        """Главная страница с описанием API"""
        return web.json_response({
            'message': 'API объявлений с системой прав',
            'endpoints': {
                'POST /register': 'Регистрация (email, password)',
                'GET /ads': 'Список всех объявлений',
                'GET /ads/{id}': 'Получить одно объявление',
                'POST /ads': 'Создать объявление (только авторизованные)',
                'PUT /ads/{id}': 'Обновить объявление (только владелец)',
                'DELETE /ads/{id}': 'Удалить объявление (только владелец)',
                'GET /test': 'Страница для тестирования API'
            }
        })
    
    async def test_page(self, request):
        """Страница для тестирования API"""
        # Определяем путь к HTML файлу
        template_path = Path(__file__).parent / 'templates' / 'test_api.html'
        
        if template_path.exists():
            # Отправляем HTML файл
            return web.FileResponse(template_path)
        
        return web.json_response(
            {'error': 'Тестовая страница не найдена'}, 
            status=404
        )

class UserView:
    """Обработчики для операций с пользователями"""
    
    async def register(self, request):
        """Регистрация нового пользователя"""
        try:
            # Парсим JSON из тела запроса
            data = await request.json()
        except:
            return web.json_response(
                {'error': 'Неверный формат JSON'}, 
                status=400
            )
        
        # Проверка наличия обязательных полей
        if not data or 'email' not in data or 'password' not in data:
            return web.json_response(
                {'error': 'Необходимо указать email и password'}, 
                status=400
            )
        
        # Проверка существования пользователя
        async with request.app['db'].async_session() as session:
            # Ищем пользователя с таким email
            result = await session.execute(
                select(User).where(User.email == data['email'])
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                return web.json_response(
                    {'error': 'Пользователь уже существует'}, 
                    status=400
                )
            
            # Создаем нового пользователя
            user = User(email=data['email'])
            user.set_password(data['password'])
            
            # Сохраняем в базу данных
            session.add(user)
            await session.commit()
            
            # Возвращаем успешный ответ
            return web.json_response(
                {
                    'message': 'Пользователь создан', 
                    'user': user.to_dict()
                }, 
                status=201
            )

class AdView:
    """Обработчики для операций с объявлениями"""
    
    async def get_all(self, request):
        """Получить все объявления"""
        async with request.app['db'].async_session() as session:
            # Загружаем объявления вместе с владельцами используя selectinload
            result = await session.execute(
                select(Ad).options(selectinload(Ad.owner))
            )
            ads = result.scalars().all()
            
            # Преобразуем в список словарей
            ads_list = []
            for ad in ads:
                ad_dict = ad.to_dict()
                
                ads_list.append(ad_dict)
            
            return web.json_response(ads_list)
    
    async def get_one(self, request):
        """Получить одно объявление"""
        ad_id = int(request.match_info['id'])
        
        async with request.app['db'].async_session() as session:
            # Загружаем объявление вместе с владельцем
            result = await session.execute(
                select(Ad)
                .options(selectinload(Ad.owner))
                .where(Ad.id == ad_id)
            )
            ad = result.scalar_one_or_none()
            
            if not ad:
                return web.json_response(
                    {'error': 'Объявление не найдено'}, 
                    status=404
                )
            
            return web.json_response(ad.to_dict())
    
    async def create(self, request):
        """Создать объявление (только авторизованные)"""
        try:
            data = await request.json()
        except:
            return web.json_response(
                {'error': 'Неверный формат JSON'}, 
                status=400
            )
        
        # Проверка наличия обязательных полей
        if not data or 'title' not in data or 'description' not in data:
            return web.json_response(
                {'error': 'Необходимо указать title и description'}, 
                status=400
            )
        
        # Создаем объявление
        async with request.app['db'].async_session() as session:
            ad = Ad(
                title=data['title'],
                description=data['description'],
                owner_id=request['user'].id,
                created_at=datetime.utcnow()
            )
            
            # Сохраняем в базу
            session.add(ad)
            await session.commit()
            
            # Теперь загружаем объявление вместе с владельцем
            result = await session.execute(
                select(Ad)
                .options(selectinload(Ad.owner))
                .where(Ad.id == ad.id)
            )
            ad_with_owner = result.scalar_one()
            
            return web.json_response(ad_with_owner.to_dict(), status=201)
    
    async def update(self, request):
        """Обновить объявление (только владелец)"""
        try:
            data = await request.json()
        except:
            return web.json_response(
                {'error': 'Неверный формат JSON'}, 
                status=400
            )
        
        # Получаем объявление из request 
        ad = request['ad']
        
        # Обновляем поля
        if 'title' in data:
            ad.title = data['title']
        if 'description' in data:
            ad.description = data['description']
        
        # Сохраняем изменения
        async with request.app['db'].async_session() as session:
            session.add(ad)
            await session.commit()
            
            # Загружаем обновленное объявление с владельцем
            result = await session.execute(
                select(Ad)
                .options(selectinload(Ad.owner))
                .where(Ad.id == ad.id)
            )
            updated_ad = result.scalar_one()
            
            return web.json_response(updated_ad.to_dict())
    
    async def delete(self, request):
        """Удалить объявление (только владелец)"""
        # Получаем объявление из request
        ad = request['ad']
        
        # Удаляем из базы
        async with request.app['db'].async_session() as session:
            await session.delete(ad)
            await session.commit()
        
        return web.json_response(
            {'message': 'Объявление удалено'}, 
            status=200
        )

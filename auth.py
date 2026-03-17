from aiohttp import web
from models import User, Ad
import base64
from sqlalchemy import select

async def authenticate(request):
    """
    Аутентификация пользователя через Basic Auth
    """
    auth_header = request.headers.get('Authorization', '')
    
    if not auth_header or not auth_header.startswith('Basic '):
        return None
    
    try:
        auth_data = auth_header.split(' ')[1]
        decoded = base64.b64decode(auth_data).decode('utf-8')
        email, password = decoded.split(':', 1)
    except Exception as e:
        print(f"❌ Ошибка декодирования auth: {e}")
        return None
    
    async with request.app['db'].async_session() as session:
        result = await session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if user and user.check_password(password):
            return user
    
    return None

def auth_required(handler):
    """
    Декоратор для проверки аутентификации
    """
    async def wrapper(request):
        user = await authenticate(request)
        
        if not user:
            return web.json_response(
                {'error': 'Неверные учетные данные'},
                status=401,
                headers={'WWW-Authenticate': 'Basic realm="Ads API"'}
            )
        
        request['user'] = user
        return await handler(request)
    
    return wrapper

def owner_required(handler):
    """
    Декоратор для проверки прав владельца объявления
    """
    async def wrapper(request):
        user = await authenticate(request)
        
        if not user:
            return web.json_response(
                {'error': 'Неверные учетные данные'},
                status=401,
                headers={'WWW-Authenticate': 'Basic realm="Ads API"'}
            )
        
        ad_id = int(request.match_info['id'])
        
        async with request.app['db'].async_session() as session:
            ad = await session.get(Ad, ad_id)
            
            if not ad:
                return web.json_response(
                    {'error': 'Объявление не найдено'},
                    status=404
                )
            
            if ad.owner_id != user.id:
                return web.json_response(
                    {'error': 'Нет прав на это действие'},
                    status=403
                )
            
            request['user'] = user
            request['ad'] = ad
            return await handler(request)
    
    return wrapper

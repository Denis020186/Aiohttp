from aiohttp import web
from config import Config
from routes import setup_routes
from middleware import error_middleware, log_middleware, cors_middleware
from models import db

async def init_app():
    app = web.Application(
        middlewares=[
            cors_middleware,
            log_middleware,
            error_middleware
        ]
    )
    
    print("🔄 Инициализация базы данных...")
    await db.init()
    app['db'] = db
    
    print("🔄 Настройка маршрутов...")
    setup_routes(app)
    
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    
    return app

async def on_startup(app):
    print("\n" + "="*60)
    print(f"🚀 Сервер запущен на http://{Config.HOST}:{Config.PORT}")
    print(f"📁 Рабочая директория: {__file__}")
    print(f"📦 База данных: {Config.DB_URL}")
    print(f"🔧 Режим отладки: {Config.DEBUG}")
    print("="*60)
    print("\n📋 Доступные endpoints:")
    print("   POST   /register     - Регистрация")
    print("   GET    /ads          - Все объявления")
    print("   GET    /ads/{id}     - Одно объявление")
    print("   POST   /ads          - Создать (нужна авторизация)")
    print("   PUT    /ads/{id}     - Обновить (только владелец)")
    print("   DELETE /ads/{id}     - Удалить (только владелец)")
    print("   GET    /test         - Тестовая страница")
    print("   GET    /             - Информация об API")
    print("="*60 + "\n")

async def on_cleanup(app):
    print("\n🛑 Остановка сервера...")
    await app['db'].close()
    print("✅ Все соединения закрыты")

if __name__ == '__main__':
    web.run_app(
        init_app(), 
        host=Config.HOST, 
        port=Config.PORT
    )

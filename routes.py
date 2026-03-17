from views import MainView, UserView, AdView
from auth import auth_required, owner_required

def setup_routes(app):
    """
    Настройка всех маршрутов приложения
    """
    # Создаем экземпляры view классов
    main_view = MainView()
    user_view = UserView()
    ad_view = AdView()
    
    # Публичные маршруты (доступны всем)
    app.router.add_get('/', main_view.home)
    app.router.add_get('/test', main_view.test_page)
    app.router.add_post('/register', user_view.register)
    app.router.add_get('/ads', ad_view.get_all)
    
    # Маршрут с параметром id (просто указываем {id})
    app.router.add_get('/ads/{id}', ad_view.get_one)
    
    # Маршруты, требующие аутентификации
    app.router.add_post('/ads', auth_required(ad_view.create))
    
    # Маршруты, требующие прав владельца
    app.router.add_put('/ads/{id}', owner_required(ad_view.update))
    app.router.add_delete('/ads/{id}', owner_required(ad_view.delete))

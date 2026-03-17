from aiohttp import web
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@web.middleware
async def error_middleware(request, handler):
    try:
        response = await handler(request)
        return response
    
    except web.HTTPException as ex:
        return web.json_response(
            {'error': ex.reason},
            status=ex.status
        )
    
    except Exception as e:
        logger.error(f"❌ Необработанная ошибка: {e}", exc_info=True)
        return web.json_response(
            {'error': 'Внутренняя ошибка сервера'},
            status=500
        )

@web.middleware
async def log_middleware(request, handler):
    start_time = time.time()
    logger.info(f"→ {request.method} {request.path}")
    
    response = await handler(request)
    
    duration = time.time() - start_time
    logger.info(f"← {request.method} {request.path} - {response.status} ({duration:.3f}с)")
    
    return response

@web.middleware
async def cors_middleware(request, handler):
    if request.method == 'OPTIONS':
        response = web.Response()
    else:
        response = await handler(request)
    
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    
    return response

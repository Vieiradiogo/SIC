from contextlib import asynccontextmanager
import json
import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from .database import Base, engine
from . import models
from .routes import router
logger = logging.getLogger('uvicorn.error')
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
app = FastAPI(title='CampusEventos - Notificações', version='0.1.0',
    description='Caixa de entrada privada. POST cria um lembrete pessoal.',
    docs_url='/api/notifications/docs', openapi_url='/api/notifications/openapi.json',
    redoc_url=None, lifespan=lifespan)
@app.middleware('http')
async def logging_middleware(request: Request, call_next):
    started = time.monotonic()
    response = await call_next(request)
    logger.info(json.dumps({'service': 'notifications', 'method': request.method,
        'path': request.url.path, 'status': response.status_code,
        'durationMs': round((time.monotonic() - started) * 1000)}))
    return response
@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    logger.error('Falha ao aceder à base de dados: %s', type(exc).__name__)
    return JSONResponse(status_code=503, content={'error': 'Base de dados indisponível.'})
app.include_router(router)

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from .routers import main_router
from . import models
from .database import engine
from .exceptions import ServiceError
from .core.middleware import setup_middlewares
from pathlib import Path
from fastapi.staticfiles import StaticFiles

models.Base.metadata.create_all(bind=engine) # в случае если alembic не будет работать

app = FastAPI(title='Social Media')

app.include_router(main_router)
setup_middlewares(app)
# Instrumentator().instrument(app).expose(app)

@app.exception_handler(ServiceError)
def service_error_handler(request: Request, exc: ServiceError):
    return JSONResponse(status_code=exc.status_code, content={'detail': exc.detail})

STATIC_DIR = Path(__file__).parent / 'static'
app.mount('/app', StaticFiles(directory=STATIC_DIR, html=True))
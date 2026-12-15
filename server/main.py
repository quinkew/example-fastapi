from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from .routers import main_router
from . import models
from .database import engine
from .exceptions import ServiceError
from .core.middleware import setup_middlewares
import os
from pathlib import Path
from fastapi.staticfiles import StaticFiles


app = FastAPI(title='Social Media')

app.include_router(main_router)
setup_middlewares(app)


@app.exception_handler(ServiceError)
def service_error_handler(request: Request, exc: ServiceError):
    return JSONResponse(status_code=exc.status_code, content={'detail': exc.detail})


# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# templates = Jinja2Templates(directory=os.path.join(BASE_DIR, 'templates'))

# posts: list[dict] = [{'title': 'Timur', 'content': 'Nice to meet you here'},
#                      {'title': 'I love pizza', 'content': 'Peperoni is classic but tasty as hell'}]

# @app.get('/home')
# def home(request: Request):
#     return templates.TemplateResponse(request, 'home.html', {'posts': posts, 'title': 'home'})


models.Base.metadata.create_all(bind=engine) # в случае если alembic не будет работать


STATIC_DIR = Path(__file__).parent / 'static'
app.mount('/app', StaticFiles(directory=STATIC_DIR, html=True))
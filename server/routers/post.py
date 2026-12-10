from .. import schemas
from ..oauth2 import get_current_user
from fastapi import status, Depends, APIRouter
from ..database import get_db
from ..service.post import PostService
from typing import List, Optional
from sqlalchemy.orm import Session
from ..cache import RedisCache, get_cache


router = APIRouter(
    prefix='/posts',
    tags=['Posts'])


def get_post_service(db:Session = Depends(get_db), cache: RedisCache = Depends(get_cache)) -> PostService:
    
    return PostService(db, cache)

@router.get("/", response_model=List[schemas.PostOut])
def get_posts(service: PostService = Depends(get_post_service), limit: int = 10, skip: int = 0, search: Optional[str] = '', current_user: dict = Depends(get_current_user)):  

    return service.get_all_posts(limit, skip, search)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse)
def create_post(post: schemas.PostCreate, service: PostService = Depends(get_post_service), current_user: dict = Depends(get_current_user)):  
    
    return service.create(post, current_user.id)


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, service: PostService = Depends(get_post_service), current_user: dict = Depends(get_current_user)):

    return service.get_post_with_id(id)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, service: PostService = Depends(get_post_service), current_user: dict = Depends(get_current_user)):

    service.delete_the_post(id, current_user.id)    # без return потому что сервис не должен затрагивать http слой

@router.put("/{id}", response_model=schemas.PostResponse)
def update_post(id: int, updated_post: schemas.PostUpdate, service: PostService = Depends(get_post_service), current_user: dict = Depends(get_current_user)):

    return service.update_the_post(id, updated_post, current_user.id)
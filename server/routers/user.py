from ..oauth2 import get_current_user
from .. import schemas
from fastapi import status, Depends, APIRouter
from typing import List
from ..services.user import UserService, get_user_service


router = APIRouter(
    prefix='/users',
    tags=['Users'])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, service: UserService = Depends(get_user_service)):
    
    return service.create_a_user(user)

@router.get('/{id}', response_model=schemas.UserOut)
def get_user(id: int, service: UserService = Depends(get_user_service)):

    return service.get_a_user(id)

@router.get('/', response_model=List[schemas.UserOut])
def get_users(service: UserService = Depends(get_user_service)):

    return service.get_all_users()

@router.delete('/delete_me', status_code=status.HTTP_204_NO_CONTENT)
def delete_user(service: UserService = Depends(get_user_service), current_user: dict = Depends(get_current_user)):

    return service.delete_a_user(current_user.id)
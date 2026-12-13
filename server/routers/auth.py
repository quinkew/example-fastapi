from fastapi import APIRouter, Depends
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from ..services.auth import AuthService, get_auth_service
from ..schemas import Token


router = APIRouter(
    tags=['Authentication']
)


@router.post('/login', response_model=Token)
def login(user_credentials:OAuth2PasswordRequestForm = Depends(), service: AuthService = Depends(get_auth_service)):

    return service.login(user_credentials)
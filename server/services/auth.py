from .. import utils, oauth2, schemas
from ..database import get_db
from ..models import User
from .. exceptions import InvalidCredentials
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from fastapi import Depends
from sqlalchemy.orm import Session


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def login(self, credentials: OAuth2PasswordRequestForm = Depends()) -> schemas.Token:
        user = self.db.query(User).filter(User.email == credentials.username).first()

        if not user or not utils.verify(credentials.password, user.password):
            raise InvalidCredentials()

        access_token = oauth2.create_access_token(data={'user_id': user.id})

        return {'access_token': access_token, 'token_type': 'bearer'}

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:

    return AuthService(db)
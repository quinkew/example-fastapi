from sqlalchemy.orm import Session
from typing import List
from server.exceptions import UserNotFound
from ..models import User
from ..cache import RedisCache, get_cache
from .. import utils, schemas
from fastapi import Depends
from ..database import get_db
from ..repositories.user import UserRepository


class UserService:
    def __init__(self, repo: UserRepository, cache: RedisCache) -> None:
        self.repo = repo
        self.cache = cache

    def create_a_user(self, user: schemas.UserCreate) -> schemas.UserOut:
        new_user = User(email=user.email, password=utils.hash_password(user.password))
        
        self.repo.create(new_user)
        self.cache.delete('users:all')

        return new_user

    def get_a_user(self, user_id: int) -> schemas.UserOut:
        key = f'users:{user_id}'

        cached = self.cache.get(key)
        if cached:
            return cached
       
        user = self.repo.get_by_id(user_id)
       
        if not user:
           raise UserNotFound(f'User with id {user_id} wasn`t found')

        self.cache.set(key, {
            'id': user.id,
            'email': user.email
        })
        self.cache.delete('users:all')
        
        return user

    def get_all_users(self) -> List[schemas.UserOut]:
        key = 'users:all'
        cached = self.cache.get(key)
        if cached:
            return cached
        
        users = self.repo.get_all()
        self.cache.set(key, [
            {'id': u.id, 'email': u.email}
            for u in users
        ])
        
        return users

    def delete_a_user(self, user_id,) -> None:
        cache_key = f'users:{user_id}'

        delete_user = self.repo.get_by_id(user_id)
        
        if not delete_user:
            raise UserNotFound(f'User with id {user_id} wasn`t found')

        self.repo.delete(delete_user)
        self.cache.delete(cache_key)
        self.cache.delete('users:all')

def get_user_service(db: Session = Depends(get_db), cache: RedisCache = Depends(get_cache)):
    
    return UserService(UserRepository(db), cache)
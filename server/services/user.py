from sqlalchemy.orm import Session
from typing import List
from server.exceptions import UserNotFound
from ..models import User
from ..cache import RedisCache, get_cache
from .. import utils, schemas
from fastapi import Depends
from ..database import get_db


class UserService:
    def __init__(self, db: Session, cache: RedisCache) -> None:
        self.db = db
        self.cache = cache

    def create_a_user(self, user: schemas.UserCreate) -> schemas.UserOut:
        hashed_password = utils.hash_password(user.password)
        user.password = hashed_password
        
        new_user = User(**user.model_dump())
        
        self.db.add(new_user)
        self.db.commit()
        self.cache.delete('users:all')
        self.db.refresh(new_user)

        return new_user

    def get_a_user(self, user_id: int) -> schemas.UserOut:
        key = f'users:{user_id}'

        cached = self.cache.get(key)
        if cached:
            return cached
       
        user = self.db.query(User).filter(User.id == user_id).first()
       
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
        
        users = self.db.query(User).all()
        self.cache.set(key, [
            {'id': u.id, 'email': u.email}
            for u in users
        ])
        
        return users

    def delete_a_user(self, user_id,) -> None:
        cache_key = f'users:{user_id}'
        
        query = self.db.query(User).filter(User.id == user_id)
        delete_user = query.first()

        if not delete_user:
            raise UserNotFound(f'User with id {user_id} wasn`t found')

        query.delete(synchronize_session=False)
        self.cache.delete(cache_key)
        self.cache.delete('users:all')
        self.db.commit()
        
def get_user_service(db: Session = Depends(get_db), cache: RedisCache = Depends(get_cache)):
    
    return UserService(db, cache)
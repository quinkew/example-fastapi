from typing import List, Optional
from .. import schemas
from ..models import Post, Vote
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..exceptions import PostNotFound, NotAuthorizedUser
from ..cache import RedisCache, get_cache
from fastapi import Depends
from ..database import get_db


class PostService:
    def __init__(self, db: Session, cache: RedisCache) -> None:
        self.db = db
        self.cache = cache

    def create(self, post_in: schemas.PostCreate, user_id: int) -> schemas.PostResponse:
        new_post = Post(owner_id = user_id, **post_in.model_dump())

        self.db.add(new_post)
        self.db.commit()
        self.db.refresh(new_post)
        
        return new_post

    def get_post_with_id(self, post_find_id: int) -> schemas.PostOut:
        key = f'posts:{post_find_id}'
        post_data = self.cache.get(key)
        if not post_data:
            post = self.db.query(Post).filter(Post.id == post_find_id).first()
            if not post:
                raise PostNotFound(f'post with id {post_find_id} wasn`t found')
            post_data = schemas.PostResponse.model_validate(post).model_dump(mode='json')
            self.cache.set(key, post_data)

        votes = self.db.query(func.count(Vote.post_id)).filter(Vote.post_id == post_find_id).scalar()

        return {'Post': post, 'votes': votes}

    def get_all_posts(self, limit:int, skip: int, search:Optional[str]) -> List[schemas.PostOut]:
        results = self.db.query(Post, func.count(Vote.post_id).label('votes')).join(
            Vote, Vote.post_id == Post.id, isouter=True).group_by(Post.id).filter(
                Post.title.contains(search)).limit(limit).offset(skip).all()
        
        posts = list()
        for post, votes in results:
            posts.append({'Post': post, 'votes': votes})

        return posts

    def delete_the_post(self, post_delete_id: int, user_id: int) -> None:
        key = f'posts:{post_delete_id}'
        post_query = self.db.query(Post).filter(Post.id == post_delete_id)
        post = post_query.first()

        if not post:
            raise PostNotFound(f'post with id {post_delete_id} wasn`t found')

        if user_id != post.owner_id:
            raise NotAuthorizedUser()

        post_query.delete(synchronize_session=False)
        self.db.commit() 
        self.cache.delete(key)

        # без return потому что сервис не должен затрагивать http слой

    def update_the_post(self, post_update_id: int, updated_post:schemas.PostUpdate, user_id: int) -> schemas.PostResponse:
        key = f'post:{post_update_id}'
        post_query = self.db.query(Post).filter(Post.id == post_update_id)
        post = post_query.first()

        if post == None:
            raise PostNotFound('post with id {post_update_id} wasn`t found')

        if user_id != post.owner_id:
            raise NotAuthorizedUser()

        post_query.update(updated_post.model_dump(), synchronize_session=False)
        self.db.commit()
        self.cache.delete(key)

        return post_query.first()

def get_post_service(db:Session = Depends(get_db), cache: RedisCache = Depends(get_cache)) -> PostService:
    
    return PostService(db, cache)
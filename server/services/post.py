from typing import List, Optional
from ..repositories.post import PostRepository
from ..repositories.vote import VoteRepository
from .. import schemas
from ..models import Post
from sqlalchemy.orm import Session
from ..exceptions import PostNotFound, NotAuthorizedUser
from ..cache import RedisCache, get_cache
from fastapi import Depends
from ..database import get_db


class PostService:
    def __init__(self, post_repo: PostRepository, vote_repo: VoteRepository, cache: RedisCache) -> None:
        self.post_repo = post_repo
        self.vote_repo = vote_repo
        self.cache = cache

    def create(self, post_in: schemas.PostCreate, user_id: int) -> schemas.PostResponse:
        new_post = Post(owner_id = user_id, **post_in.model_dump())
        self.post_repo.create(new_post)
        return new_post

    def get_post_with_id(self, post_find_id: int) -> schemas.PostOut:
        key = f'posts:{post_find_id}'
        post_data = self.cache.get(key)
        if post_data is None:
            post = self.post_repo.get_by_id(post_find_id)
            if post is None:
                raise PostNotFound(f'post with id {post_find_id} wasn`t found')
            post_data = schemas.PostResponse.model_validate(post).model_dump(mode='json')
            self.cache.set(key, post_data)

        votes = self.vote_repo.count_for_post(post_find_id)

        return {'Post': post_data, 'votes': votes}

    def get_all_posts(self, limit:int, skip: int, search:Optional[str]) -> List[schemas.PostOut]:
        results = self.post_repo.get_all_with_votes(limit, skip, search)
        posts = list()
        for post, votes in results:
            posts.append({'Post': post, 'votes': votes})

        return posts

    def delete_the_post(self, post_delete_id: int, user_id: int) -> None:
        key = f'posts:{post_delete_id}'
        post = self.post_repo.get_by_id(post_delete_id)

        if not post:
            raise PostNotFound(f'post with id {post_delete_id} wasn`t found')

        if user_id != post.owner_id:
            raise NotAuthorizedUser()

        self.post_repo.delete(post)
        self.cache.delete(key)

        # без return потому что сервис не должен затрагивать http слой

    def update_the_post(self, post_update_id: int, updated_post:schemas.PostUpdate, user_id: int) -> schemas.PostResponse:
        key = f'post:{post_update_id}'
        post = self.post_repo.get_by_id(post_update_id)

        if post == None:
            raise PostNotFound('post with id {post_update_id} wasn`t found')

        if user_id != post.owner_id:
            raise NotAuthorizedUser()

        self.post_repo.update(post, **updated_post.model_dump(exclude_unset=True))
        self.cache.delete(key)

        return post

def get_post_service(db:Session = Depends(get_db), cache: RedisCache = Depends(get_cache)) -> PostService:
    
    return PostService(PostRepository(db), VoteRepository(db), cache)
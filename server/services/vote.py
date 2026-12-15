from fastapi import Depends
from sqlalchemy.orm import Session
from ..exceptions import AlreadyVoted, PostNotFound, VoteNotFound
from ..cache import RedisCache, get_cache
from ..database import get_db
from .. import schemas
from ..repositories.vote import VoteRepository
from ..repositories.post import PostRepository

class VoteService:
    def __init__(self, vote_repo: VoteRepository, post_repo: PostRepository, cache: RedisCache):
        self.vote_repo = vote_repo
        self.post_repo = post_repo
        self.cache = cache

    def to_vote(self, vote: schemas.Vote, user_id: int) -> dict:
        post = self.post_repo.get_by_id(vote.post_id)
        
        if not post:
            raise PostNotFound('post with id {vote.post_id} wasn`t found')

        key = f'posts:{vote.post_id}'
        found_vote = self.vote_repo.get(vote.post_id, user_id)

        if vote.dir == 1:
            if found_vote:
                raise AlreadyVoted('Authorized user already vote this')

            self.vote_repo.add(vote.post_id, user_id)
            self.cache.delete(key)

            return {'message': 'succefully voted'}

        else:
            if not found_vote:
                raise VoteNotFound('vote doesn`t exist')

            self.vote_repo.delete(found_vote)
            self.cache.delete(key)

            return {'messsage': 'succefully devoted'}


def get_vote_service(db: Session = Depends(get_db), cache: RedisCache = Depends(get_cache)) -> VoteService:

    return VoteService(VoteRepository(db), PostRepository(db), cache)
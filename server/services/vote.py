from fastapi import Depends
from sqlalchemy.orm import Session
from ..exceptions import AlreadyVoted, PostNotFound, VoteNotFound
from ..cache import RedisCache, get_cache
from ..database import get_db
from .. import schemas
from ..models import Post, Vote


class VoteService:
    def __init__(self, db: Session, cache: RedisCache):
        self.db = db
        self.cache = cache

    def to_vote(self, vote: schemas.Vote, user: int) -> dict:
        post = self.db.query(Post).filter(Post.id == vote.post_id).first()
        key = f'posts:{vote.post_id}'
        if not post:
            raise PostNotFound('post with id {vote.post_id} wasn`t found')

        vote_query = self.db.query(Vote).filter(Vote.post_id == vote.post_id, Vote.user_id == user)
        found_vote = vote_query.first()

        if vote.dir == 1:
            if found_vote:
                raise AlreadyVoted('Authorized user already vote this')

            new_vote = Vote(post_id = vote.post_id, user_id = user)
            self.db.add(new_vote)
            self.db.commit()
            self.cache.delete(key)

            return {'message': 'succefully voted'}

        else:
            if not found_vote:
                raise VoteNotFound('vote doesn`t exist')

            vote_query.delete(synchronize_session=False)
            self.db.commit()
            self.cache.delete(key)

            return {'messsage': 'succefully devoted'}


def get_vote_service(db: Session = Depends(get_db), cache: RedisCache = Depends(get_cache)) -> VoteService:

    return VoteService(db, cache)

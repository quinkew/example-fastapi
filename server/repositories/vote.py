from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import Vote


class VoteRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, post_id: int, user_id: int) -> Vote | None:
        return self.db.query(Vote).filter(Vote.post_id == post_id, Vote.user_id == user_id).first()

    def add(self, post_id: int, user_id: int) -> Vote:
        vote = Vote(post_id=post_id, user_id=user_id)
        self.db.add(vote)
        self.db.commit()
        return vote

    def delete(self, vote: Vote) -> None:
        self.db.delete(vote)
        self.db.commit()

    def count_for_post(self, post_id: int) -> int:
        return self.db.query(func.count(Vote.post_id)).filter(Vote.post_id == post_id).scalar()
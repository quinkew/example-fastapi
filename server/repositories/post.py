from sqlalchemy import func
from sqlalchemy.orm import Session
from ..models import Post, Vote


class PostRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, new_post) -> Post:
        self.db.add(new_post)
        self.db.commit()
        self.db.refresh(new_post)
        return new_post    

    def get_by_id(self, post_id: int):
        return self.db.query(Post).filter(Post.id == post_id).first()

    def get_all_with_votes(self, limit: int, skip: int, search: str) -> list[tuple[Post, int]]:
        return self.db.query(Post, func.count(Vote.post_id).label('votes')).join(
            Vote, Vote.post_id == Post.id, isouter=True).group_by(Post.id).filter(
                Post.title.contains(search)).limit(limit).offset(skip).all()

    def delete(self, post: Post) -> None:
        self.db.delete(post)
        self.db.commit()        

    def update(self, post: Post, **data) -> Post:
        for field, value in data.items():
            setattr(post, field, value)
        self.db.commit()
        self.db.refresh(post)
        return post
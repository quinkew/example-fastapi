from fastapi import APIRouter, Depends, status
from ..services.vote import VoteService, get_vote_service
from .. import oauth2, schemas


router = APIRouter(
    prefix='/vote',
    tags=['Vote']
)


@router.post('/', status_code=status.HTTP_201_CREATED)
def vote(vote: schemas.Vote, service: VoteService = Depends(get_vote_service), current_user: dict = Depends(oauth2.get_current_user)):
    
    return service.to_vote(vote, current_user.id)
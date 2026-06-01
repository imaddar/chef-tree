from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import models, schemas
from auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

XP_PER_LEVEL = 500


@router.get("/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.get("/me/completions")
def get_my_completions(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    completions = (
        db.query(models.UserCompletion)
        .filter(models.UserCompletion.user_id == current_user.id)
        .order_by(models.UserCompletion.completed_at.desc())
        .all()
    )
    return completions

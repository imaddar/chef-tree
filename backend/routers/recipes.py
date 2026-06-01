from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas
from auth import get_current_user

router = APIRouter(prefix="/recipes", tags=["recipes"])

XP_PER_LEVEL = 500


def _compute_level(xp: int) -> int:
    return max(1, xp // XP_PER_LEVEL + 1)


def _unlock_eligible_nodes(user: models.User, db: Session):
    completed_recipe_ids = {c.recipe_id for c in user.completions}
    unlocked_node_ids = {u.node_id for u in user.unlocked_nodes}

    candidate_nodes = (
        db.query(models.SkillNode)
        .filter(models.SkillNode.id.notin_(unlocked_node_ids))
        .all()
    )

    for node in candidate_nodes:
        if user.xp < node.xp_required:
            continue
        prereq_ids = [p.id for p in node.prerequisites]
        if not prereq_ids:
            db.add(models.UserUnlockedNode(user_id=user.id, node_id=node.id))
            continue
        # Check if all prerequisites are unlocked
        if all(pid in unlocked_node_ids for pid in prereq_ids):
            if node.node_type == "recipe" and node.recipe_id in completed_recipe_ids:
                db.add(models.UserUnlockedNode(user_id=user.id, node_id=node.id))
            elif node.node_type == "technique":
                db.add(models.UserUnlockedNode(user_id=user.id, node_id=node.id))

    db.commit()


@router.get("/", response_model=List[schemas.RecipeOut])
def list_recipes(db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    return db.query(models.Recipe).all()


@router.get("/{recipe_id}", response_model=schemas.RecipeOut)
def get_recipe(recipe_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.post("/{recipe_id}/complete", response_model=schemas.CompletionOut)
def complete_recipe(
    recipe_id: int,
    payload: schemas.CompletionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    completion = models.UserCompletion(
        user_id=current_user.id,
        recipe_id=recipe_id,
        rating=payload.rating,
        notes=payload.notes,
    )
    db.add(completion)

    current_user.xp += recipe.xp_reward
    current_user.level = _compute_level(current_user.xp)
    db.commit()
    db.refresh(completion)

    _unlock_eligible_nodes(current_user, db)

    return {
        "id": completion.id,
        "recipe_id": completion.recipe_id,
        "completed_at": completion.completed_at,
        "rating": completion.rating,
        "notes": completion.notes,
        "xp_earned": recipe.xp_reward,
    }

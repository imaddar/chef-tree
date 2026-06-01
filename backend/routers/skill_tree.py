from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas
from auth import get_current_user

router = APIRouter(prefix="/skill-tree", tags=["skill-tree"])


@router.get("/", response_model=List[schemas.SkillNodeOut])
def get_skill_tree(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    nodes = db.query(models.SkillNode).all()
    unlocked_node_ids = {u.node_id for u in current_user.unlocked_nodes}

    result = []
    for node in nodes:
        result.append(
            schemas.SkillNodeOut(
                id=node.id,
                node_type=node.node_type,
                tier=node.tier,
                position_x=node.position_x,
                position_y=node.position_y,
                xp_required=node.xp_required,
                recipe=node.recipe,
                technique=node.technique,
                prerequisite_ids=[p.id for p in node.prerequisites],
                unlocked=node.id in unlocked_node_ids,
            )
        )
    return result

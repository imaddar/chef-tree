from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# Auth
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    xp: int
    level: int
    created_at: datetime

    class Config:
        from_attributes = True


# Techniques
class TechniqueOut(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


# Recipes
class RecipeOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    difficulty: int
    xp_reward: int
    cuisine: Optional[str]
    image_url: Optional[str]
    techniques: List[TechniqueOut] = []

    class Config:
        from_attributes = True


# Skill tree
class SkillNodeOut(BaseModel):
    id: int
    node_type: str
    tier: int
    position_x: float
    position_y: float
    xp_required: int
    recipe: Optional[RecipeOut]
    technique: Optional[TechniqueOut]
    prerequisite_ids: List[int] = []
    unlocked: bool = False

    class Config:
        from_attributes = True


# Completions
class CompletionCreate(BaseModel):
    recipe_id: int
    rating: Optional[int] = None
    notes: Optional[str] = None


class CompletionOut(BaseModel):
    id: int
    recipe_id: int
    completed_at: datetime
    rating: Optional[int]
    notes: Optional[str]
    xp_earned: int

    class Config:
        from_attributes = True

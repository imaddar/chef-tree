from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

# Many-to-many: skill node prerequisites
node_prerequisites = Table(
    "node_prerequisites",
    Base.metadata,
    Column("node_id", Integer, ForeignKey("skill_nodes.id"), primary_key=True),
    Column("requires_node_id", Integer, ForeignKey("skill_nodes.id"), primary_key=True),
)

# Many-to-many: recipe techniques
recipe_techniques = Table(
    "recipe_techniques",
    Base.metadata,
    Column("recipe_id", Integer, ForeignKey("recipes.id"), primary_key=True),
    Column("technique_id", Integer, ForeignKey("techniques.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    completions = relationship("UserCompletion", back_populates="user")
    unlocked_nodes = relationship("UserUnlockedNode", back_populates="user")


class Technique(Base):
    __tablename__ = "techniques"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text)

    recipes = relationship("Recipe", secondary=recipe_techniques, back_populates="techniques")


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    instructions = Column(Text)
    difficulty = Column(Integer, default=1)  # 1-5
    xp_reward = Column(Integer, default=50)
    cuisine = Column(String)
    image_url = Column(String)

    techniques = relationship("Technique", secondary=recipe_techniques, back_populates="recipes")
    skill_node = relationship("SkillNode", back_populates="recipe", uselist=False)
    completions = relationship("UserCompletion", back_populates="recipe")


class SkillNode(Base):
    __tablename__ = "skill_nodes"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=True)
    technique_id = Column(Integer, ForeignKey("techniques.id"), nullable=True)
    node_type = Column(String, nullable=False)  # "recipe" or "technique"
    tier = Column(Integer, default=1)  # visual tier in the tree
    position_x = Column(Float, default=0)
    position_y = Column(Float, default=0)
    xp_required = Column(Integer, default=0)  # min XP to unlock

    recipe = relationship("Recipe", back_populates="skill_node")
    technique = relationship("Technique")
    prerequisites = relationship(
        "SkillNode",
        secondary=node_prerequisites,
        primaryjoin=id == node_prerequisites.c.node_id,
        secondaryjoin=id == node_prerequisites.c.requires_node_id,
    )
    unlocked_by = relationship("UserUnlockedNode", back_populates="node")


class UserCompletion(Base):
    __tablename__ = "user_completions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False)
    completed_at = Column(DateTime(timezone=True), server_default=func.now())
    rating = Column(Integer)  # user self-rating 1-5
    notes = Column(Text)

    user = relationship("User", back_populates="completions")
    recipe = relationship("Recipe", back_populates="completions")


class UserUnlockedNode(Base):
    __tablename__ = "user_unlocked_nodes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    node_id = Column(Integer, ForeignKey("skill_nodes.id"), nullable=False)
    unlocked_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="unlocked_nodes")
    node = relationship("SkillNode", back_populates="unlocked_by")

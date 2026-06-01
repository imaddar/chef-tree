"""Seed the database with starter recipes, techniques, and skill tree nodes."""
from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Techniques
techniques_data = [
    ("Boiling", "Cooking food in boiling water or broth"),
    ("Frying", "Cooking food in hot oil"),
    ("Sautéing", "Quickly cooking food in a small amount of fat over high heat"),
    ("Roasting", "Cooking food in an oven with dry heat"),
    ("Braising", "Slow-cooking in liquid after searing"),
    ("Emulsifying", "Combining two immiscible liquids into a stable mixture"),
    ("Knife Skills", "Precise cutting, dicing, and julienning techniques"),
    ("Baking", "Cooking with dry heat in an oven, typically for bread/pastry"),
]

techs = {}
for name, desc in techniques_data:
    t = models.Technique(name=name, description=desc)
    db.add(t)
    db.flush()
    techs[name] = t

# Recipes
recipes_data = [
    # (name, desc, difficulty, xp, cuisine, [techniques])
    ("Boiled Egg", "Perfect soft or hard boiled egg", 1, 25, "Universal", ["Boiling"]),
    ("Scrambled Eggs", "Fluffy scrambled eggs", 1, 30, "Universal", ["Frying"]),
    ("Grilled Cheese", "Classic grilled cheese sandwich", 1, 40, "American", ["Frying"]),
    ("Pasta Aglio e Olio", "Garlic and olive oil pasta", 2, 75, "Italian", ["Boiling", "Sautéing"]),
    ("Roast Chicken", "Whole roasted chicken with herbs", 2, 100, "French", ["Roasting", "Knife Skills"]),
    ("French Omelette", "Classic rolled French omelette", 3, 120, "French", ["Sautéing", "Knife Skills"]),
    ("Beef Stew", "Hearty braised beef stew", 3, 150, "American", ["Braising", "Knife Skills"]),
    ("Hollandaise Sauce", "Classic butter emulsion sauce", 4, 200, "French", ["Emulsifying"]),
    ("Croissants", "Flaky laminated butter pastry", 5, 350, "French", ["Baking", "Knife Skills"]),
    ("Beef Wellington", "Beef tenderloin in pastry crust", 5, 400, "British", ["Roasting", "Braising", "Baking", "Knife Skills"]),
]

recipes = {}
for name, desc, diff, xp, cuisine, tech_names in recipes_data:
    r = models.Recipe(
        name=name,
        description=desc,
        difficulty=diff,
        xp_reward=xp,
        cuisine=cuisine,
        instructions=f"Instructions for {name} go here.",
    )
    for tn in tech_names:
        r.techniques.append(techs[tn])
    db.add(r)
    db.flush()
    recipes[name] = r

# Skill Tree Nodes
nodes_data = [
    # (recipe_name, tier, x, y, xp_required, [prereq_recipe_names])
    ("Boiled Egg",         1, 0.5, 0.9, 0,   []),
    ("Scrambled Eggs",     1, 0.2, 0.9, 0,   []),
    ("Grilled Cheese",     1, 0.8, 0.9, 0,   []),
    ("Pasta Aglio e Olio", 2, 0.35, 0.65, 50,  ["Boiled Egg", "Scrambled Eggs"]),
    ("Roast Chicken",      2, 0.7, 0.65, 50,  ["Grilled Cheese"]),
    ("French Omelette",    3, 0.2, 0.4, 150, ["Scrambled Eggs", "Pasta Aglio e Olio"]),
    ("Beef Stew",          3, 0.65, 0.4, 150, ["Roast Chicken"]),
    ("Hollandaise Sauce",  4, 0.35, 0.2, 300, ["French Omelette"]),
    ("Croissants",         4, 0.65, 0.2, 300, ["Beef Stew"]),
    ("Beef Wellington",    5, 0.5, 0.05, 600, ["Hollandaise Sauce", "Croissants"]),
]

skill_nodes = {}
for recipe_name, tier, x, y, xp_req, _ in nodes_data:
    node = models.SkillNode(
        recipe_id=recipes[recipe_name].id,
        node_type="recipe",
        tier=tier,
        position_x=x,
        position_y=y,
        xp_required=xp_req,
    )
    db.add(node)
    db.flush()
    skill_nodes[recipe_name] = node

# Wire prerequisites
for recipe_name, _, _, _, _, prereqs in nodes_data:
    node = skill_nodes[recipe_name]
    for prereq_name in prereqs:
        node.prerequisites.append(skill_nodes[prereq_name])

db.commit()
db.close()
print("Database seeded successfully.")

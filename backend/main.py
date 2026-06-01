from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
import models
from routers import auth, users, recipes, skill_tree

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chef Tree API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(recipes.router)
app.include_router(skill_tree.router)


@app.get("/health")
def health():
    return {"status": "ok"}

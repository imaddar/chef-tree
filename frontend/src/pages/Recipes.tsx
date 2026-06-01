import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";

interface Recipe {
  id: number;
  name: string;
  description: string;
  difficulty: number;
  xp_reward: number;
  cuisine: string;
  techniques: { id: number; name: string }[];
}

export default function Recipes() {
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/recipes/").then((r) => {
      setRecipes(r.data);
      setLoading(false);
    });
  }, []);

  if (loading) return <div className="loading">Loading recipes...</div>;

  return (
    <div className="recipes-page">
      <div className="page-header">
        <Link to="/" className="back-link">← Dashboard</Link>
        <h1>Recipes</h1>
      </div>

      <div className="recipes-grid">
        {recipes.map((r) => (
          <Link to={`/recipes/${r.id}`} key={r.id} className="recipe-card">
            <div className="recipe-card-header">
              <h3>{r.name}</h3>
              <span className="difficulty">{"⭐".repeat(r.difficulty)}</span>
            </div>
            <p className="recipe-cuisine">{r.cuisine}</p>
            <p className="recipe-description">{r.description}</p>
            <div className="recipe-tags">
              {r.techniques.map((t) => (
                <span key={t.id} className="tag">{t.name}</span>
              ))}
            </div>
            <div className="recipe-xp">+{r.xp_reward} XP</div>
          </Link>
        ))}
      </div>
    </div>
  );
}

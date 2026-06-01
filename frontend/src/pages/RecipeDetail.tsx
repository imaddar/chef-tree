import { useEffect, useState, FormEvent } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import api from "../api";
import { useAuth } from "../context/AuthContext";

interface Recipe {
  id: number;
  name: string;
  description: string;
  instructions: string;
  difficulty: number;
  xp_reward: number;
  cuisine: string;
  techniques: { id: number; name: string }[];
}

export default function RecipeDetail() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [rating, setRating] = useState(5);
  const [notes, setNotes] = useState("");
  const [completing, setCompleting] = useState(false);
  const [result, setResult] = useState<{ xp_earned: number } | null>(null);

  useEffect(() => {
    api.get(`/recipes/${id}`).then((r) => setRecipe(r.data));
  }, [id]);

  const handleComplete = async (e: FormEvent) => {
    e.preventDefault();
    setCompleting(true);
    try {
      const r = await api.post(`/recipes/${id}/complete`, { recipe_id: Number(id), rating, notes });
      setResult(r.data);
    } finally {
      setCompleting(false);
    }
  };

  if (!recipe) return <div className="loading">Loading...</div>;

  return (
    <div className="recipe-detail-page">
      <div className="page-header">
        <Link to="/recipes" className="back-link">← Recipes</Link>
      </div>

      <div className="recipe-detail-card">
        <div className="recipe-detail-header">
          <h1>{recipe.name}</h1>
          <span className="difficulty">{"⭐".repeat(recipe.difficulty)}</span>
        </div>
        <p className="recipe-cuisine">{recipe.cuisine}</p>
        <p>{recipe.description}</p>

        <div className="recipe-tags">
          {recipe.techniques.map((t) => (
            <span key={t.id} className="tag">{t.name}</span>
          ))}
        </div>

        <h3>Instructions</h3>
        <p className="instructions">{recipe.instructions}</p>

        <div className="xp-badge">+{recipe.xp_reward} XP on completion</div>

        {result ? (
          <div className="completion-result">
            <h2>🎉 Recipe completed!</h2>
            <p>You earned <strong>+{result.xp_earned} XP</strong></p>
            <button onClick={() => navigate("/skill-tree")}>View Skill Tree</button>
          </div>
        ) : (
          <form onSubmit={handleComplete} className="completion-form">
            <h3>Mark as Cooked</h3>
            <label>
              Your rating:
              <select value={rating} onChange={(e) => setRating(Number(e.target.value))}>
                {[1, 2, 3, 4, 5].map((n) => (
                  <option key={n} value={n}>{n} ⭐</option>
                ))}
              </select>
            </label>
            <label>
              Notes (optional):
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="How did it go?"
              />
            </label>
            <button type="submit" disabled={completing}>
              {completing ? "Logging..." : "I cooked this! 🍳"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}

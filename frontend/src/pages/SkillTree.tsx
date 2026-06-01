import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";

interface SkillNode {
  id: number;
  node_type: string;
  tier: number;
  position_x: number;
  position_y: number;
  xp_required: number;
  unlocked: boolean;
  prerequisite_ids: number[];
  recipe?: { id: number; name: string; difficulty: number; xp_reward: number };
  technique?: { id: number; name: string };
}

export default function SkillTree() {
  const [nodes, setNodes] = useState<SkillNode[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/skill-tree/").then((r) => {
      setNodes(r.data);
      setLoading(false);
    });
  }, []);

  if (loading) return <div className="loading">Loading skill tree...</div>;

  const nodeMap = new Map(nodes.map((n) => [n.id, n]));

  return (
    <div className="skill-tree-page">
      <div className="page-header">
        <Link to="/" className="back-link">← Dashboard</Link>
        <h1>Skill Tree</h1>
      </div>

      <div className="skill-tree-canvas">
        {/* SVG edges */}
        <svg className="skill-tree-svg" viewBox="0 0 1 1" preserveAspectRatio="none">
          {nodes.map((node) =>
            node.prerequisite_ids.map((pid) => {
              const parent = nodeMap.get(pid);
              if (!parent) return null;
              return (
                <line
                  key={`${pid}-${node.id}`}
                  x1={parent.position_x}
                  y1={parent.position_y}
                  x2={node.position_x}
                  y2={node.position_y}
                  stroke={node.unlocked ? "#f59e0b" : "#374151"}
                  strokeWidth="0.005"
                />
              );
            })
          )}
        </svg>

        {/* Nodes */}
        {nodes.map((node) => {
          const label = node.recipe?.name ?? node.technique?.name ?? "?";
          const diff = node.recipe?.difficulty ?? 0;
          return (
            <div
              key={node.id}
              className={`skill-node ${node.unlocked ? "unlocked" : "locked"}`}
              style={{
                left: `${node.position_x * 100}%`,
                top: `${node.position_y * 100}%`,
              }}
            >
              <div className="skill-node-inner">
                <span className="skill-node-stars">{"⭐".repeat(diff)}</span>
                <span className="skill-node-name">{label}</span>
                <span className="skill-node-xp">+{node.recipe?.xp_reward ?? 0} XP</span>
                {node.unlocked && node.recipe && (
                  <Link to={`/recipes/${node.recipe.id}`} className="skill-node-link">
                    Cook it →
                  </Link>
                )}
                {!node.unlocked && (
                  <span className="skill-node-locked-label">🔒 {node.xp_required} XP</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

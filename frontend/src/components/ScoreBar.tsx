import '@/styles/global.css';

interface ScoreBarProps {
  score: number;
}

export function ScoreBar({ score }: ScoreBarProps) {
  const normalized = Math.max(0, Math.min(score, 100));

  return (
    <div className="score-bar">
      <div className="score-bar__meta">
        <span>Consistency Score</span>
        <strong>{Math.round(normalized)}%</strong>
      </div>
      <div className="score-bar__track" aria-label="Consistency score progress bar">
        <div className="score-bar__fill" style={{ width: `${normalized}%` }} />
      </div>
    </div>
  );
}

import { clamp } from '@/utils/formatters';
import type { ScoreBreakdown } from '@/types/compiler';

type ScoreMeterProps = {
  score: number;
  breakdown?: ScoreBreakdown;
};

const BREAKDOWN_LABELS: Record<keyof ScoreBreakdown, string> = {
  schema_completeness: 'Schema Completeness',
  relationship_integrity: 'Relationship Integrity',
  api_coverage: 'API Coverage',
  auth_consistency: 'Auth Consistency',
  validation_quality: 'Validation Quality',
};

function SubScoreBar({ label, value }: { label: string; value: number }) {
  const safe = clamp(value, 0, 100);
  const color = safe >= 85 ? '#22c55e' : safe >= 70 ? '#f59e0b' : '#ef4444';
  return (
    <div className="sub-score-row">
      <div className="sub-score-labels">
        <span className="sub-score-label">{label}</span>
        <span className="sub-score-value" style={{ color }}>{safe.toFixed(0)}%</span>
      </div>
      <div className="score-track score-track--sm" aria-hidden="true">
        <div
          className="score-track__fill"
          style={{ width: `${safe}%`, background: color }}
        />
      </div>
    </div>
  );
}

export function ScoreMeter({ score, breakdown }: ScoreMeterProps) {
  const safeScore = clamp(score, 0, 100);
  const label = safeScore >= 85 ? 'Strong' : safeScore >= 70 ? 'Good' : 'Needs Attention';

  return (
    <section className="panel score-panel">
      <div className="score-panel__top">
        <div>
          <p className="eyebrow">Consistency Score</p>
          <h3>{safeScore.toFixed(0)}%</h3>
        </div>
        <span className="status-pill status-pill--accent">{label}</span>
      </div>

      <div className="score-track" aria-hidden="true">
        <div className="score-track__fill" style={{ width: `${safeScore}%` }} />
      </div>

      <p className="score-caption">
        Weighted from schema completeness, relationships, API coverage, auth, and validation quality.
      </p>

      {breakdown && (
        <div className="score-breakdown">
          <p className="eyebrow" style={{ marginTop: '1rem' }}>Score Breakdown</p>
          {(Object.keys(BREAKDOWN_LABELS) as Array<keyof ScoreBreakdown>).map((key) => (
            <SubScoreBar
              key={key}
              label={BREAKDOWN_LABELS[key]}
              value={breakdown[key]}
            />
          ))}
        </div>
      )}
    </section>
  );
}

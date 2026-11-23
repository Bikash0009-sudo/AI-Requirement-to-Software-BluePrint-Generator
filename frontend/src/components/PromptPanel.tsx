import type { ChangeEvent } from 'react';

interface PromptPanelProps {
  prompt: string;
  onPromptChange: (value: string) => void;
  onGenerate: () => void;
  loading: boolean;
  canSubmit: boolean;
}

export function PromptPanel({ prompt, onPromptChange, onGenerate, loading, canSubmit }: PromptPanelProps) {
  const handleChange = (event: ChangeEvent<HTMLTextAreaElement>) => onPromptChange(event.target.value);

  return (
    <section className="panel panel--prompt">
      <div className="panel__header">
        <div>
          <p className="eyebrow">Input</p>
          <h2>Describe the app you want to compile</h2>
        </div>
        <span className="chip chip--accent">POST /compile/full</span>
      </div>

      <label className="prompt-input">
        <span className="prompt-input__label">Application Prompt</span>
        <textarea
          value={prompt}
          onChange={handleChange}
          placeholder="Example: Build a hospital management system with patient records, appointments, doctors, and role-based access."
          rows={10}
        />
      </label>

      <div className="panel__footer">
        <p className="panel__hint">The backend will return a validated application specification in structured JSON.</p>
        <button className="button button--primary" type="button" onClick={onGenerate} disabled={!canSubmit}>
          {loading ? 'Generating...' : 'Generate Specification'}
        </button>
      </div>
    </section>
  );
}

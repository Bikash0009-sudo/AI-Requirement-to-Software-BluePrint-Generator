type PromptInputProps = {
  value: string;
  onChange: (value: string) => void;
  onGenerate: () => void;
  onReset: () => void;
  disabled?: boolean;
};

type SuggestionItem = {
  emoji: string;
  label: string;
  prompt: string;
};

const SUGGESTIONS: SuggestionItem[] = [
  {
    emoji: '✅',
    label: 'Task Manager',
    prompt: 'Build a team task manager with roles, kanban board, due dates, notifications, and project grouping.',
  },
  {
    emoji: '🛒',
    label: 'E-Commerce',
    prompt: 'Create an online marketplace with product listings, cart, checkout, and Stripe payments.',
  },
  {
    emoji: '🏥',
    label: 'Hospital',
    prompt: 'Design a hospital management system with patients, appointments, secure medical records, and role-based access.',
  },
  {
    emoji: '🎓',
    label: 'Education',
    prompt: 'Build a school management system with students, teachers, courses, attendance, grades, and role-based access.',
  },
  {
    emoji: '📱',
    label: 'Social Network',
    prompt: 'Create a social media platform with user profiles, posts, feeds, likes, comments, follows, and messaging.',
  },
  {
    emoji: '💼',
    label: 'CRM',
    prompt: 'Build a CRM platform with leads, contacts, sales pipelines, activity logs, and analytics.',
  },
];

export function PromptInput({ value, onChange, onGenerate, onReset, disabled = false }: PromptInputProps) {
  return (
    <section className="panel panel--soft prompt-panel">
      <div className="panel__header">
        <div>
          <p className="eyebrow">Build prompt</p>
          <h2>Describe the application you want to generate</h2>
        </div>
        <div className="prompt-actions">
          <button className="button button--ghost" type="button" onClick={onReset} disabled={disabled}>
            Reset
          </button>
          <button className="button button--primary" type="button" onClick={onGenerate} disabled={disabled}>
            {disabled ? 'Generating...' : 'Generate Blueprint'}
          </button>
        </div>
      </div>

      <label className="prompt-input">
        <span className="sr-only">Application prompt</span>
        <textarea
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="Example: Build a task management app for teams with roles, projects, kanban board, deadlines, and notifications."
          rows={7}
          spellCheck={false}
        />
      </label>

      <div className="suggestions" aria-label="Prompt examples">
        {SUGGESTIONS.map((item) => (
          <button
            key={item.label}
            className="suggestion-chip"
            type="button"
            onClick={() => onChange(item.prompt)}
            disabled={disabled}
            title={item.prompt}
          >
            <span className="suggestion-chip__emoji">{item.emoji}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </div>
    </section>
  );
}

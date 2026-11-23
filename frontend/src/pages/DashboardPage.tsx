import { ErrorBanner } from '@/components/ErrorBanner';
import { LoadingState } from '@/components/LoadingState';
import { PromptInput } from '@/components/PromptInput';
import { ResultSectionView } from '@/components/ResultSection';
import { ScoreMeter } from '@/components/ScoreMeter';
import { useCompiler } from '@/hooks/useCompiler';

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? '';

function Header() {
  return (
    <header className="hero">
      <div>
        <p className="eyebrow">AI Requirement-to-Software BluePrint Generator</p>
        <h1>Generate complete software blueprints from a single sentence</h1>
        <p className="hero__description">
          Describe your application idea in plain language. AI Requirement-to-Software BluePrint Generator generates intent analysis, database schema,
          API endpoints, relationships, access rules, workflows, and validation — instantly.
        </p>
      </div>
      <div className="hero-card">
        <span>Backend</span>
        <strong>POST /compile/full</strong>
        <p>5-stage AI pipeline: Intent → Design → Schema → Validation → Assembly</p>
      </div>
    </header>
  );
}

function ExportButtons({ specId }: { specId: string }) {
  const handleExportJson = () => {
    window.open(`${API_BASE}/export/json/${specId}`, '_blank');
  };

  const handleExportMarkdown = () => {
    window.open(`${API_BASE}/export/markdown/${specId}`, '_blank');
  };

  const handleExportPdf = () => {
    window.print();
  };

  return (
    <div className="export-buttons">
      <p className="eyebrow" style={{ marginBottom: '0.5rem' }}>Export Blueprint</p>
      <div className="export-button-row">
        <button className="button button--ghost" type="button" onClick={handleExportJson} title="Download JSON blueprint">
          ⬇ JSON
        </button>
        <button className="button button--ghost" type="button" onClick={handleExportMarkdown} title="Download Markdown blueprint">
          📄 Markdown
        </button>
        <button className="button button--ghost" type="button" onClick={handleExportPdf} title="Print / Save as PDF">
          🖨 PDF
        </button>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <section className="panel empty-dashboard">
      <div className="empty-dashboard__icon">⚙️</div>
      <p className="eyebrow">Ready</p>
      <h3>Your blueprint will appear here</h3>
      <p>
        Describe an application idea and AI Requirement-to-Software BluePrint Generator will generate a complete software blueprint — including intent,
        schema, APIs, relationships, access rules, workflows, and validation.
      </p>
      <p className="empty-dashboard__hint">
        Pick a template from the prompt gallery or write your own description.
      </p>
    </section>
  );
}

export default function DashboardPage() {
  const { prompt, setPrompt, data, loading, error, submit, reset, canSubmit } = useCompiler();

  const consistencyScore = data?.validation.consistency_score ?? 0;
  const scoreBreakdown = data?.validation.score_breakdown;

  return (
    <main className="app-shell">
      <div className="app-background" aria-hidden="true" />
      <div className="app-container">
        <Header />

        <section className="content-grid">
          <div className="left-column">
            <PromptInput
              value={prompt}
              onChange={setPrompt}
              onGenerate={submit}
              onReset={reset}
              disabled={!canSubmit}
            />
            <ScoreMeter score={consistencyScore} breakdown={scoreBreakdown} />
            {data?.spec_id && <ExportButtons specId={data.spec_id} />}
            {error ? <ErrorBanner message={error} /> : null}
          </div>

          <div className="right-column">
            {loading ? (
              <LoadingState />
            ) : data ? (
              <ResultSectionView
                intent={data.intent}
                validation={data.validation}
                tables={data.design.db_tables}
                endpoints={data.design.api_endpoints}
                relationships={data.design.relationships}
                accessRules={data.design.access_rules}
                workflows={data.design.workflows ?? []}
                appType={data.intent.app_type}
                generatedAt={data.generated_at}
              />
            ) : (
              <EmptyState />
            )}
          </div>
        </section>
      </div>
    </main>
  );
}

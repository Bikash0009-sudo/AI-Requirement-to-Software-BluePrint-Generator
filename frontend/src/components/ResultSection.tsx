import { formatBoolean, formatList, toTitleCase } from '@/utils/formatters';
import type {
  AccessRule,
  APIEndpoint,
  DBTable,
  DomainWorkflow,
  IntentOutput,
  Relationship,
  ValidationResult,
} from '@/types/compiler';

// ---------------------------------------------------------------------------
// Layout primitives
// ---------------------------------------------------------------------------
type ResultSectionProps = {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
};

function Section({ title, subtitle, children }: ResultSectionProps) {
  return (
    <section className="panel result-section">
      <header className="result-section__header">
        <div>
          <p className="eyebrow">Specification</p>
          <h3>{title}</h3>
        </div>
        {subtitle ? <p className="result-section__subtitle">{subtitle}</p> : null}
      </header>
      {children}
    </section>
  );
}

type KeyValueProps = {
  label: string;
  value: string | number | boolean | React.ReactNode;
};

function KeyValue({ label, value }: KeyValueProps) {
  return (
    <div className="kv-row">
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

function RecordList({ items }: { items: string[] }) {
  return (
    <div className="tag-list">
      {items.map((item) => (
        <span className="tag" key={item}>
          {item}
        </span>
      ))}
    </div>
  );
}

function JsonTable({ rows }: { rows: Array<{ label: string; value: string }> }) {
  return (
    <dl className="kv-grid">
      {rows.map((row) => (
        <KeyValue key={row.label} label={row.label} value={row.value} />
      ))}
    </dl>
  );
}

// ---------------------------------------------------------------------------
// Intent panel
// ---------------------------------------------------------------------------
function IntentPanel({ intent, generatedAt }: { intent: IntentOutput; generatedAt: string }) {
  const nfrs = intent.non_functional_requirements ?? {};
  const arch = intent.architecture_recommendations ?? {};
  const deploy = intent.deployment_recommendations ?? {};

  return (
    <>
      <JsonTable
        rows={[
          { label: 'App Name', value: intent.app_name },
          { label: 'Type', value: toTitleCase(intent.app_type) },
          { label: 'Target Users', value: intent.target_users },
          { label: 'Auth Required', value: formatBoolean(intent.auth_required) },
          { label: 'Generated', value: generatedAt },
        ]}
      />
      <div className="inline-blocks">
        <div>
          <span>Features</span>
          <RecordList items={intent.core_features} />
        </div>
        <div>
          <span>Roles</span>
          <RecordList items={intent.user_roles} />
        </div>
        <div>
          <span>Entities</span>
          <RecordList items={intent.data_entities} />
        </div>
      </div>

      {Object.keys(nfrs).length > 0 && (
        <div className="nfr-block">
          <p className="eyebrow" style={{ marginTop: '1.25rem' }}>Non-Functional Requirements</p>
          {Object.entries(nfrs).map(([category, items]) =>
            items.length > 0 ? (
              <div key={category} className="nfr-category">
                <span className="nfr-category__label">{toTitleCase(category.replace(/_/g, ' '))}</span>
                <RecordList items={items} />
              </div>
            ) : null
          )}
        </div>
      )}

      {Object.keys(arch).length > 0 && (
        <div className="nfr-block">
          <p className="eyebrow" style={{ marginTop: '1.25rem' }}>Architecture Recommendations</p>
          <dl className="kv-grid">
            {Object.entries(arch).map(([k, v]) => (
              <KeyValue key={k} label={toTitleCase(k.replace(/_/g, ' '))} value={v} />
            ))}
          </dl>
        </div>
      )}

      {Object.keys(deploy).length > 0 && (
        <div className="nfr-block">
          <p className="eyebrow" style={{ marginTop: '1.25rem' }}>Deployment Recommendations</p>
          <dl className="kv-grid">
            {Object.entries(deploy).map(([k, v]) => (
              <KeyValue key={k} label={toTitleCase(k.replace(/_/g, ' '))} value={v} />
            ))}
          </dl>
        </div>
      )}
    </>
  );
}

// ---------------------------------------------------------------------------
// Table card
// ---------------------------------------------------------------------------
function TableCard({ table }: { table: DBTable }) {
  return (
    <article className="table-card">
      <div className="table-card__header">
        <h4>{toTitleCase(table.name)}</h4>
        <span>{table.fields.length} fields</span>
      </div>
      <div className="field-list">
        {table.fields.map((field) => (
          <div className="field-pill" key={`${table.name}.${field.name}`}>
            <strong>{field.name}</strong>
            <span>{field.type}</span>
            <small>{field.required ? 'required' : 'optional'}</small>
            {field.unique ? <em>unique</em> : null}
          </div>
        ))}
      </div>
    </article>
  );
}

// ---------------------------------------------------------------------------
// Endpoint card — realistic response preview
// ---------------------------------------------------------------------------
function formatResponsePreview(schema: Record<string, unknown>): string {
  try {
    // If it has a nested "data" array, show the first item
    if (Array.isArray(schema.data) && schema.data.length > 0) {
      const preview = schema.data[0];
      return JSON.stringify(preview, null, 2).slice(0, 300);
    }
    // Otherwise show the whole schema, truncated
    const s = JSON.stringify(schema, null, 2);
    return s.length > 300 ? s.slice(0, 300) + '\n  ...' : s;
  } catch {
    return '{}';
  }
}

function EndpointCard({ endpoint }: { endpoint: APIEndpoint }) {
  const preview = formatResponsePreview(endpoint.response_schema);
  return (
    <article className="spec-card">
      <div className="spec-card__header">
        <span className={`method method--${endpoint.method.toLowerCase()}`}>{endpoint.method}</span>
        <code>{endpoint.path}</code>
      </div>
      <p>{endpoint.description}</p>
      <div className="endpoint-response-preview">
        <span className="eyebrow" style={{ fontSize: '0.65rem' }}>Response Example</span>
        <pre className="response-pre">{preview}</pre>
      </div>
    </article>
  );
}

// ---------------------------------------------------------------------------
// Relationship card
// ---------------------------------------------------------------------------
function RelationshipCard({ relationship }: { relationship: Relationship }) {
  return (
    <article className="spec-card spec-card--compact">
      <div className="spec-card__header">
        <span className="status-pill">{relationship.relation_type}</span>
        <code>{relationship.source_table}.{relationship.source_field}</code>
      </div>
      <p>
        References <strong>{relationship.target_table}</strong>
      </p>
    </article>
  );
}

// ---------------------------------------------------------------------------
// Access rule card
// ---------------------------------------------------------------------------
function AccessRuleCard({ rule }: { rule: AccessRule }) {
  return (
    <article className="spec-card spec-card--compact">
      <div className="spec-card__header">
        <span className="status-pill status-pill--accent">{rule.role}</span>
        <code>{toTitleCase(rule.resource)}</code>
      </div>
      <p>{formatList(rule.actions)}</p>
    </article>
  );
}

// ---------------------------------------------------------------------------
// Workflow card
// ---------------------------------------------------------------------------
function WorkflowCard({ workflow }: { workflow: DomainWorkflow }) {
  return (
    <article className="table-card">
      <div className="table-card__header">
        <h4>{workflow.name}</h4>
        <span>{workflow.steps.length} steps</span>
      </div>
      <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
        {workflow.description}
      </p>
      <div className="field-list">
        {workflow.steps.map((step) => (
          <div className="field-pill" key={step.step}>
            <strong>{step.step}. {step.name}</strong>
            <span className="status-pill status-pill--accent" style={{ fontSize: '0.65rem' }}>{step.actor}</span>
            <small style={{ display: 'block', marginTop: '0.25rem' }}>{step.description}</small>
          </div>
        ))}
      </div>
    </article>
  );
}

// ---------------------------------------------------------------------------
// Validation card
// ---------------------------------------------------------------------------
function ValidationCard({ validation }: { validation: ValidationResult }) {
  const issueGroups = [
    { title: 'Errors', items: validation.issues.filter((issue) => issue.severity === 'error') },
    { title: 'Warnings', items: validation.warnings.filter((issue) => issue.severity === 'warning') },
    { title: 'Info', items: [...validation.issues, ...validation.warnings].filter((issue) => issue.severity === 'info') },
  ];

  return (
    <div className="validation-stack">
      <div className="validation-summary">
        <div>
          <span>Passed</span>
          <strong>{formatBoolean(validation.validation_passed)}</strong>
        </div>
        <div>
          <span>Issues</span>
          <strong>{validation.issues_found ?? validation.issues.length}</strong>
        </div>
        <div>
          <span>Warnings</span>
          <strong>{validation.warnings_found ?? validation.warnings.length}</strong>
        </div>
        <div>
          <span>Auto-fixes</span>
          <strong>{validation.auto_fixes_applied ?? validation.auto_fixes.length}</strong>
        </div>
      </div>

      {validation.auto_fixes.length > 0 ? (
        <div className="fix-list">
          {validation.auto_fixes.map((fix) => (
            <div className="fix-chip" key={fix}>
              {fix}
            </div>
          ))}
        </div>
      ) : null}

      <div className="issue-groups">
        {issueGroups.map((group) => (
          <div key={group.title} className="issue-group">
            <h4>{group.title}</h4>
            {group.items.length > 0 ? (
              group.items.map((issue) => (
                <article className="issue-card" key={issue.id}>
                  <div className="issue-card__header">
                    <span className={`severity severity--${issue.severity}`}>{issue.severity}</span>
                    {issue.location ? <code>{issue.location}</code> : null}
                  </div>
                  <p>{issue.message}</p>
                  {issue.suggestion ? <small>Suggestion: {issue.suggestion}</small> : null}
                </article>
              ))
            ) : (
              <div className="empty-state">No {group.title.toLowerCase()} reported.</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Main export
// ---------------------------------------------------------------------------
type CompilerResultsProps = {
  intent: IntentOutput;
  validation: ValidationResult;
  tables: DBTable[];
  endpoints: APIEndpoint[];
  relationships: Relationship[];
  accessRules: AccessRule[];
  workflows: DomainWorkflow[];
  appType: string;
  generatedAt: string;
};

export function ResultSectionView({
  intent,
  validation,
  tables,
  endpoints,
  relationships,
  accessRules,
  workflows,
  appType,
  generatedAt,
}: CompilerResultsProps) {
  const crudEndpoints = endpoints.filter((ep) => !ep.path.includes('/assign') && !ep.path.includes('/complete') && !ep.path.includes('/checkout') && !ep.path.includes('/book') && !ep.path.includes('/like') && !ep.path.includes('/follow') && !ep.path.includes('/process') && !ep.path.includes('/mark') && !ep.path.includes('/submit') && !ep.path.includes('/search') && !ep.path.includes('/status') && !ep.path.includes('/dashboard') && !ep.path.includes('/history') && !ep.path.includes('/schedule') && !ep.path.includes('/report') && !ep.path.includes('/send') && !ep.path.includes('/move') && !ep.path.includes('/convert') && !ep.path.includes('/log') && !ep.path.includes('/track') && !ep.path.includes('/cancel') && !ep.path.includes('/upload') && !ep.path.includes('/invoice') && !ep.path.includes('/availability') && !ep.path.includes('/reserve') && !ep.path.includes('/featured') && !ep.path.includes('/feed') && !ep.path.includes('/followers') && !ep.path.includes('/following') && !ep.path.includes('/share') && !ep.path.includes('/note') && !ep.path.includes('/upcoming') && !ep.path.includes('/variance') && !ep.path.includes('/balance') && !ep.path.includes('/cash') && !ep.path.includes('/performance') && !ep.path.includes('/timetable') && !ep.path.includes('/publish') && !ep.path.includes('/summary') && !ep.path.includes('/clear') && !ep.path.includes('/add') && !ep.path.includes('/read') && !ep.path.includes('/overview'));
  const businessEndpoints = endpoints.filter((ep) => !crudEndpoints.includes(ep));

  return (
    <div className="results-grid">
      <Section title="Intent & Architecture" subtitle={appType}>
        <IntentPanel intent={intent} generatedAt={generatedAt} />
      </Section>

      <Section title="Validation Report" subtitle="Pipeline quality and repair status">
        <ValidationCard validation={validation} />
      </Section>

      <Section title="Database Schema" subtitle={`${tables.length} tables`}>
        {tables.map((table) => <TableCard key={table.name} table={table} />)}
      </Section>

      <Section title="CRUD API Endpoints" subtitle={`${crudEndpoints.length} routes`}>
        {crudEndpoints.map((endpoint) => (
          <EndpointCard key={`${endpoint.method}:${endpoint.path}`} endpoint={endpoint} />
        ))}
      </Section>

      {businessEndpoints.length > 0 && (
        <Section title="Business API Endpoints" subtitle={`${businessEndpoints.length} domain-specific routes`}>
          {businessEndpoints.map((endpoint) => (
            <EndpointCard key={`${endpoint.method}:${endpoint.path}`} endpoint={endpoint} />
          ))}
        </Section>
      )}

      {workflows.length > 0 && (
        <Section title="Application Workflows" subtitle={`${workflows.length} workflows`}>
          {workflows.map((wf) => <WorkflowCard key={wf.name} workflow={wf} />)}
        </Section>
      )}

      <Section title="Relationships" subtitle={`${relationships.length} links`}>
        {relationships.map((relationship) => (
          <RelationshipCard
            key={`${relationship.source_table}.${relationship.source_field}`}
            relationship={relationship}
          />
        ))}
      </Section>

      <Section title="Access Control Rules" subtitle={`${accessRules.length} permissions`}>
        {accessRules.map((rule) => (
          <AccessRuleCard key={`${rule.role}:${rule.resource}`} rule={rule} />
        ))}
      </Section>
    </div>
  );
}

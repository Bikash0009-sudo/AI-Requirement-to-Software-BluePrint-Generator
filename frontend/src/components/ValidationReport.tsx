import type { ValidationResult } from '@/types/compiler';

interface ValidationReportProps {
  validation: ValidationResult;
}

export function ValidationReport({ validation }: ValidationReportProps) {
  const issueCount = validation.issues.length;
  const warningCount = validation.warnings.length;

  return (
    <div className="validation-report">
      <div className="validation-report__summary">
        <span className={validation.validation_passed ? 'status-pill status-pill--success' : 'status-pill status-pill--danger'}>
          {validation.validation_passed ? 'Validation Passed' : 'Validation Failed'}
        </span>
        <div className="validation-report__counts">
          <span>{issueCount} issues</span>
          <span>{warningCount} warnings</span>
          <span>{validation.auto_fixes.length} auto-fixes</span>
        </div>
      </div>

      <div className="validation-report__grid">
        <div>
          <h4>Issues</h4>
          {issueCount === 0 ? <p className="empty-state">No blocking issues detected.</p> : null}
          {validation.issues.map((issue) => (
            <article key={issue.id} className={`issue issue--${issue.severity}`}>
              <strong>{issue.message}</strong>
              {issue.suggestion ? <p>{issue.suggestion}</p> : null}
            </article>
          ))}
        </div>
        <div>
          <h4>Warnings</h4>
          {warningCount === 0 ? <p className="empty-state">No warnings reported.</p> : null}
          {validation.warnings.map((warning) => (
            <article key={warning.id} className="issue issue--warning">
              <strong>{warning.message}</strong>
              {warning.suggestion ? <p>{warning.suggestion}</p> : null}
            </article>
          ))}
        </div>
      </div>

      {validation.auto_fixes.length > 0 ? (
        <div className="validation-report__fixes">
          <h4>Auto-fixes</h4>
          <ul className="structured-list">
            {validation.auto_fixes.map((fix) => (
              <li key={fix}>{fix}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}

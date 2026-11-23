import type { CompileRequest, CompileResponse } from '@/types/compiler';

const DEFAULT_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '';

export class CompilerApiError extends Error {
  readonly status: number;
  readonly details: unknown;

  constructor(message: string, status: number, details?: unknown) {
    super(message);
    this.name = 'CompilerApiError';
    this.status = status;
    this.details = details;
  }
}

const createAbortController = (timeoutMs: number): { controller: AbortController; timeoutId: number } => {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);
  return { controller, timeoutId };
};

export async function compileApplication(request: CompileRequest): Promise<CompileResponse> {
  const { controller, timeoutId } = createAbortController(90000);

  try {
    const response = await fetch(`${DEFAULT_BASE_URL}/compile/full`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
      signal: controller.signal,
    });

    if (!response.ok) {
      let details: unknown = null;
      try {
        details = await response.json();
      } catch {
        details = await response.text();
      }

      throw new CompilerApiError(
        `Compilation failed with status ${response.status}`,
        response.status,
        details,
      );
    }

    return (await response.json()) as CompileResponse;
  } finally {
    window.clearTimeout(timeoutId);
  }
}

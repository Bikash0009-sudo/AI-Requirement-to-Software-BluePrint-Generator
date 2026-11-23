export function clamp(value: number, min: number, max: number): number {
  return Math.min(Math.max(value, min), max);
}

export function formatBoolean(value: boolean): string {
  return value ? "Yes" : "No";
}

export function formatList(items: string[] = []): string {
  if (!items.length) return "None";
  return items.join(", ");
}

export function toTitleCase(value: string): string {
  return value
    .replace(/[_-]/g, " ")
    .replace(/\w\S*/g, (txt) =>
      txt.charAt(0).toUpperCase() + txt.substring(1).toLowerCase()
    );
}

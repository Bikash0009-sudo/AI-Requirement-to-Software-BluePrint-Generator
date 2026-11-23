interface StructuredListProps {
  items: string[];
  emptyLabel: string;
}

export function StructuredList({ items, emptyLabel }: StructuredListProps) {
  if (!items.length) {
    return <p className="empty-state">{emptyLabel}</p>;
  }

  return (
    <ul className="structured-list">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

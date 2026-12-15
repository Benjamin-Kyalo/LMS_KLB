export default function EmptyState({ title, hint, action, headingLevel = 3 }) {
  const Heading = `h${headingLevel}`;
  return (
    <div className="empty-state">
      <Heading>{title}</Heading>
      {hint && <p className="muted">{hint}</p>}
      {action}
    </div>
  );
}

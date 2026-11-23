export function LoadingState() {
  return (
    <div className="loading-shell" role="status" aria-live="polite">
      <div className="loading-orb loading-orb--one" />
      <div className="loading-orb loading-orb--two" />
      <div className="loading-content">
        <p className="eyebrow">Compiling specification</p>
        <h3>Generating intent, design, validation, and assembly</h3>
        <p>Waiting for the backend pipeline to finish. This usually takes a few seconds.</p>
      </div>
    </div>
  );
}

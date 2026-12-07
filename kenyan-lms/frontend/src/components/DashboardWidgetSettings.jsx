import { ArrowDown, ArrowUp } from "lucide-react";

export default function DashboardWidgetSettings({ sections, layout, setLayout, save, saving, error }) {
  const rankedSections = [...sections].sort((a, b) => {
    const ai = layout.order.indexOf(a.id);
    const bi = layout.order.indexOf(b.id);
    return (ai < 0 ? sections.indexOf(a) : ai) - (bi < 0 ? sections.indexOf(b) : bi);
  });

  function toggle(id) {
    setLayout((current) => ({
      ...current,
      hidden: current.hidden.includes(id)
        ? current.hidden.filter((item) => item !== id)
        : [...current.hidden, id],
    }));
  }

  function move(id, offset) {
    const visible = sections.map((section) => section.id);
    const currentOrder = [...visible].sort((a, b) => {
      const ai = layout.order.indexOf(a);
      const bi = layout.order.indexOf(b);
      return (ai < 0 ? visible.indexOf(a) : ai) - (bi < 0 ? visible.indexOf(b) : bi);
    });
    const index = currentOrder.indexOf(id);
    const target = index + offset;
    if (target < 0 || target >= currentOrder.length) return;
    [currentOrder[index], currentOrder[target]] = [currentOrder[target], currentOrder[index]];
    setLayout((current) => ({ ...current, order: currentOrder }));
  }

  return (
    <details className="panel dashboard-customizer">
      <summary>Personalize your dashboard</summary>
      <p className="muted">Choose which sections appear and change their order. Your choices are saved to your account.</p>
      <div className="dashboard-customizer-list">
        {rankedSections.map((section, index) => (
          <div className="dashboard-customizer-row" key={section.id}>
            <label className="checkline">
              <input type="checkbox" checked={!layout.hidden.includes(section.id)} onChange={() => toggle(section.id)} />
              {section.label}
            </label>
            <div className="dashboard-customizer-actions">
              <button type="button" className="ghost small" aria-label={`Move ${section.label} up`} disabled={index === 0} onClick={() => move(section.id, -1)}><ArrowUp size={16} /></button>
              <button type="button" className="ghost small" aria-label={`Move ${section.label} down`} disabled={index === rankedSections.length - 1} onClick={() => move(section.id, 1)}><ArrowDown size={16} /></button>
            </div>
          </div>
        ))}
      </div>
      {error && <p className="notice error" role="alert">{error}</p>}
      <div className="form-actions"><button type="button" className="secondary" onClick={save} disabled={saving}>{saving ? "Saving…" : "Save dashboard"}</button></div>
    </details>
  );
}

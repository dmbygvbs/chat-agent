import { ModelInfo } from "../types";

export function ModelSelector({ models, selectedModel, onChange }: { models: ModelInfo[]; selectedModel: string; onChange: (id: string) => void }) {
  return (
    <div className="relative inline-flex">
      <select
        value={selectedModel}
        onChange={e => onChange(e.target.value)}
        className="appearance-none bg-[var(--color-surface)] border border-[var(--color-border)] hover:border-[var(--color-border-light)] rounded-lg pl-3 pr-7 py-1.5 text-[0.72em] cursor-pointer outline-none focus:border-[var(--color-accent)] focus:shadow-[0_0_0_2px_rgba(59,130,246,0.12)] transition-all"
      >
        {models.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}
      </select>
      <svg className="absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none text-[var(--color-text-muted)]" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="6 9 12 15 18 9"/></svg>
    </div>
  );
}

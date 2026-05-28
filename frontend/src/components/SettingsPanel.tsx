import { useEffect, useRef } from "react";

export type Theme = "dark-slate" | "dark-noir" | "dark-navy" | "light-classic" | "light-warm";

export interface Settings {
  theme: Theme;
  fontSize: number;
}

interface Props {
  settings: Settings;
  onChange: (s: Settings) => void;
  onClose: () => void;
}

const themes: { id: Theme; label: string; colors: string[] }[] = [
  { id: "dark-slate", label: "石板灰",    colors: ["#1c1c22", "#3b82f6", "#24242e"] },
  { id: "dark-noir",  label: "纯黑",      colors: ["#0a0a0f", "#818cf8", "#12121a"] },
  { id: "dark-navy",  label: "深蓝",      colors: ["#0f1729", "#38bdf8", "#1a2332"] },
  { id: "light-classic", label: "经典白",  colors: ["#ffffff", "#3b82f6", "#f8f9fa"] },
  { id: "light-warm", label: "暖灰",       colors: ["#faf8f5", "#d97706", "#f0ebe3"] },
];

export function SettingsPanel({ settings, onChange, onClose }: Props) {
  const panelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (panelRef.current && !panelRef.current.contains(e.target as Node)) onClose();
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [onClose]);

  return (
    <div
      ref={panelRef}
      className="absolute right-4 top-full mt-2 w-72 bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl shadow-xl z-50 p-5 animate-slide-up"
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-[0.85em] font-semibold">设置</h3>
        <button onClick={onClose} className="text-[var(--color-text-muted)] hover:text-[var(--color-text)] cursor-pointer p-1">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
      </div>

      {/* Font size slider */}
      <div className="mb-5">
        <div className="flex items-center justify-between mb-2">
          <span className="text-[0.7em] text-[var(--color-text-secondary)]">字体大小</span>
          <span className="text-[0.7em] font-medium tabular-nums">{settings.fontSize}px</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-[0.65em] text-[var(--color-text-muted)]">A</span>
          <input
            type="range"
            min="12"
            max="20"
            step="1"
            value={settings.fontSize}
            onChange={e => onChange({ ...settings, fontSize: Number(e.target.value) })}
            className="flex-1 h-1.5 rounded-full appearance-none cursor-pointer"
            style={{
              background: `linear-gradient(to right, var(--color-accent) 0%, var(--color-accent) ${((settings.fontSize - 12) / 8) * 100}%, var(--color-border) ${((settings.fontSize - 12) / 8) * 100}%, var(--color-border) 100%)`,
              outline: "none",
            }}
          />
          <span className="text-[0.85em] text-[var(--color-text-muted)]">A</span>
        </div>
      </div>

      {/* Theme picker */}
      <div>
        <span className="text-[0.7em] text-[var(--color-text-secondary)] block mb-2">配色方案</span>
        <div className="space-y-1.5">
          {themes.map(t => (
            <button
              key={t.id}
              onClick={() => onChange({ ...settings, theme: t.id })}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg cursor-pointer transition-colors text-left ${
                settings.theme === t.id ? "bg-[var(--color-accent-muted)] ring-1 ring-[var(--color-accent)]" : "hover:bg-[var(--color-surface-hover)]"
              }`}
            >
              <div className="flex gap-0.5 shrink-0">
                {t.colors.map((c, i) => (
                  <span
                    key={i}
                    className="w-4 h-4 rounded-full border border-[var(--color-border)]"
                    style={{ background: c }}
                  />
                ))}
              </div>
              <span className={`text-[0.72em] ${settings.theme === t.id ? "text-[var(--color-accent)] font-medium" : "text-[var(--color-text-secondary)]"}`}>
                {t.label}
              </span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

import { Conversation } from "../types";
import { View } from "../App";

interface SidebarProps {
  width: number;
  conversations: Conversation[];
  activeConvId: string | null;
  view: View;
  onSelectConv: (id: string) => void;
  onDeleteConv: (id: string) => void;
  onNewChat: () => void;
  onViewChange: (v: View) => void;
}

export function Sidebar({ width, conversations, activeConvId, view, onSelectConv, onDeleteConv, onNewChat, onViewChange }: SidebarProps) {
  return (
    <aside style={{ width }} className="bg-[var(--color-surface)] border-r border-[var(--color-border-subtle)] flex flex-col shrink-0 select-none">
      <div className="px-4 pt-4 pb-3">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-[var(--color-accent)]" />
            <span className="font-semibold tracking-tight text-[0.9em]">ChatAgent</span>
          </div>
          <button
            onClick={onNewChat}
            className="w-7 h-7 flex items-center justify-center rounded-lg text-[var(--color-text-muted)] hover:text-[var(--color-accent)] hover:bg-[var(--color-accent-muted)] transition-colors cursor-pointer"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          </button>
        </div>
        <div className="flex rounded-[10px] bg-[var(--color-bg)] p-1">
          <button onClick={() => onViewChange("chat")} className={`flex-1 py-1.5 font-medium rounded-[8px] transition-colors cursor-pointer text-[0.72em] ${view === "chat" ? "bg-[var(--color-surface)] text-[var(--color-text)] shadow-sm" : "text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)]"}`}>对话</button>
          <button onClick={() => onViewChange("documents")} className={`flex-1 py-1.5 font-medium rounded-[8px] transition-colors cursor-pointer text-[0.72em] ${view === "documents" ? "bg-[var(--color-surface)] text-[var(--color-text)] shadow-sm" : "text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)]"}`}>知识库</button>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto px-3 pb-3">
        {conversations.length === 0 ? (
          <p className="text-[0.7em] text-[var(--color-text-muted)] text-center mt-12">暂无对话</p>
        ) : (
          conversations.map((c) => (
            <div
              key={c.id}
              onClick={() => onSelectConv(c.id)}
              className={`group flex items-center gap-2 px-3 py-2 rounded-r-lg cursor-pointer transition-colors border-l-2 ${
                activeConvId === c.id
                  ? "border-l-[var(--color-accent)] bg-[var(--color-accent-muted)] text-[var(--color-text)]"
                  : "border-l-transparent text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-hover)] hover:text-[var(--color-text)]"
              }`}
            >
              <span className="flex-1 truncate text-[0.72em] leading-tight">{c.title}</span>
              <button onClick={(e) => { e.stopPropagation(); onDeleteConv(c.id); }}
                className="opacity-0 group-hover:opacity-100 p-1 text-[var(--color-text-muted)] hover:text-[var(--color-danger)] transition-all cursor-pointer rounded">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
              </button>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}

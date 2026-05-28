import { Message } from "../types";

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <div className={`animate-slide-up ${isUser ? "" : ""}`}>
      <div className="flex items-center gap-2 mb-2">
        <span className={`w-1.5 h-1.5 rounded-full ${isUser ? "bg-[var(--color-text-muted)]" : "bg-[var(--color-accent)]"}`} />
        <span className="text-[0.55em] font-semibold tracking-wide uppercase text-[var(--color-text-muted)]">
          {isUser ? "YOU" : "ASSISTANT"}
        </span>
      </div>
      <div className={`leading-relaxed whitespace-pre-wrap break-words rounded-xl px-4 py-3 ${
        isUser
          ? "bg-[var(--color-surface)] border border-[var(--color-border-subtle)]"
          : "bg-[var(--color-accent-muted)] border border-transparent"
      }`}
        dangerouslySetInnerHTML={{ __html: renderContent(message.content) }}
      />
    </div>
  );
}

function renderContent(text: string): string {
  let html = text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/`{3}(\w*)\n?([\s\S]*?)`{3}/g, '<pre class="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg p-4 my-4 overflow-x-auto font-mono text-[0.82em] leading-relaxed"><code>$2</code></pre>')
    .replace(/`([^`]+)`/g, '<code class="bg-[var(--color-accent-muted)] text-[var(--color-accent)] px-1.5 py-0.5 rounded font-mono text-[0.85em]">$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br/>");
  return html;
}

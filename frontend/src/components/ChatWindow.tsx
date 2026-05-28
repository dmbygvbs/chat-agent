import { useState, useEffect, useRef, useLayoutEffect } from "react";
import { Message, ModelInfo } from "../types";
import { api } from "../services/api";
import { useWebSocket } from "../hooks/useWebSocket";
import { MessageBubble } from "./MessageBubble";
import { ModelSelector } from "./ModelSelector";
import { SettingsPanel, type Settings } from "./SettingsPanel";

interface Props {
  convId: string | null;
  models: ModelInfo[];
  selectedModel: string;
  onModelChange: (id: string) => void;
  onNewChat: () => void;
  onConvUpdated: () => void;
  onConvCreated: (id: string) => void;
  settings: Settings;
  onSettingsChange: (s: Settings) => void;
  settingsOpen: boolean;
  onToggleSettings: () => void;
}

export function ChatWindow({ convId, models, selectedModel, onModelChange, onNewChat, onConvUpdated, onConvCreated, settings, onSettingsChange, settingsOpen, onToggleSettings }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastRagUsed, setLastRagUsed] = useState(false);
  const sendingRef = useRef(false);
  const justCreatedRef = useRef(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const { connect, send } = useWebSocket();

  useEffect(() => {
    if (!convId) { setMessages([]); setError(""); setLastRagUsed(false); return; }
    if (justCreatedRef.current) { justCreatedRef.current = false; return; }
    api.getConversation(convId).then(d => setMessages(d.messages || [])).catch(() => {});
  }, [convId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streaming]);

  useLayoutEffect(() => {
    const ta = textareaRef.current;
    if (!ta) return;
    ta.style.height = "auto";
    ta.style.height = Math.min(ta.scrollHeight, window.innerHeight * 0.4) + "px";
  }, [input]);

  const handleSend = async () => {
    if (sendingRef.current) return;
    const text = input.trim();
    if (!text || loading) return;
    sendingRef.current = true;
    setInput(""); setError(""); setLastRagUsed(false);
    let cid = convId;
    if (!cid) {
      try { const c = await api.createConversation(undefined, selectedModel); cid = c.id; onConvCreated(cid); justCreatedRef.current = true; }
      catch { setError("创建对话失败"); sendingRef.current = false; return; }
    }
    setMessages(p => [...p, { id: Date.now().toString(), conversation_id: cid!, role: "user", content: text, created_at: new Date().toISOString() }]);
    setLoading(true); setStreaming("");
    try {
      connect(cid!, {
        onToken: t => setStreaming(p => p + t),
        onDone: (ragUsed) => {
          setStreaming(s => { if (s) setMessages(p => [...p, { id: (Date.now()+1).toString(), conversation_id: cid!, role: "assistant", content: s, created_at: new Date().toISOString() }]); return ""; });
          setLoading(false); onConvUpdated(); sendingRef.current = false;
          if (ragUsed) setLastRagUsed(true);
        },
        onError: e => { setStreaming(""); setLoading(false); setError(e); sendingRef.current = false; },
      });
      setTimeout(() => send(text, selectedModel), 100);
    } catch { setLoading(false); setError("连接失败"); sendingRef.current = false; }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  const isEmpty = !convId && messages.length === 0;

  return (
    <div className="flex-1 flex flex-col min-h-0">
      <div className="px-4 py-2 border-b border-[var(--color-border-subtle)] flex items-center justify-between shrink-0 relative">
        <ModelSelector models={models} selectedModel={selectedModel} onChange={onModelChange} />
        <div className="flex items-center gap-1">
          <button onClick={onToggleSettings} className={`w-7 h-7 flex items-center justify-center rounded-lg cursor-pointer transition-colors ${settingsOpen ? "bg-[var(--color-accent-muted)] text-[var(--color-accent)]" : "text-[var(--color-text-muted)] hover:text-[var(--color-text)] hover:bg-[var(--color-surface-hover)]"}`}>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
          </button>
          <button onClick={onNewChat} className="text-[0.7em] text-[var(--color-text-muted)] hover:text-[var(--color-accent)] px-3 py-1.5 rounded-lg hover:bg-[var(--color-accent-muted)] cursor-pointer transition-colors">新对话</button>
        </div>
        {settingsOpen && (
          <SettingsPanel settings={settings} onChange={onSettingsChange} onClose={onToggleSettings} />
        )}
      </div>

      <div className="flex-1 overflow-y-auto px-4">
        <div className="max-w-[768px] mx-auto py-8 space-y-8">
          {isEmpty ? (
            <div className="flex flex-col items-center justify-center">
              <div className="w-12 h-12 rounded-full bg-[var(--color-accent-muted)] flex items-center justify-center mb-6">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--color-accent)" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
                </svg>
              </div>
              <h1 className="text-[1.6em] font-bold tracking-tight mb-3">ChatAgent</h1>
              <p className="text-[var(--color-text-muted)] text-[0.8em]">智能个人助理 · 多模型切换 · 知识库问答</p>
            </div>
          ) : (
            messages.map(m => <MessageBubble key={m.id} message={m} />)
          )}

          {streaming && (
            <div className="animate-slide-up">
              <div className="flex items-center gap-2 mb-2">
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--color-accent)]" />
                <span className="text-[0.6em] font-semibold tracking-wide uppercase text-[var(--color-text-muted)]">ASSISTANT</span>
              </div>
              <div className="leading-relaxed whitespace-pre-wrap break-words">
                {streaming}<span className="inline-block w-[2px] h-[1.1em] bg-[var(--color-accent)] ml-0.5 align-text-bottom animate-pulse rounded-sm" />
              </div>
            </div>
          )}

          {!loading && !streaming && lastRagUsed && (
            <div className="flex items-center gap-2 text-[0.6em] text-[var(--color-success)] animate-fade-in">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
              以上回答参考了知识库文档
            </div>
          )}

          {loading && !streaming && (
            <div className="flex gap-1.5 py-3 pl-1">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--color-text-muted)] animate-typing" />
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--color-text-muted)] animate-typing [animation-delay:0.2s]" />
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--color-text-muted)] animate-typing [animation-delay:0.4s]" />
            </div>
          )}
          {error && (
            <div className="flex items-start gap-2 text-[0.7em] text-[var(--color-danger)] bg-red-500/5 border border-red-500/10 rounded-lg px-4 py-3">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="mt-0.5 shrink-0"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              {error}
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="shrink-0 px-4 pb-5">
        <div className="max-w-[768px] mx-auto">
          <div className="flex gap-2.5 bg-[var(--color-surface)] border border-[var(--color-border)] hover:border-[var(--color-border-light)] focus-within:border-[var(--color-accent)] focus-within:shadow-[0_0_0_3px_rgba(59,130,246,0.12)] rounded-2xl px-4 py-3 transition-all duration-200">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="输入消息... (Enter 发送，Shift+Enter 换行)"
              rows={1}
              className="flex-1 bg-transparent resize-none placeholder:text-[var(--color-text-muted)] placeholder:opacity-50 outline-none py-1 leading-relaxed max-h-[40vh] text-[0.85em]"
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || loading}
              className="self-end shrink-0 w-8 h-8 flex items-center justify-center rounded-lg bg-[var(--color-accent)] hover:bg-[var(--color-accent-hover)] disabled:bg-transparent disabled:text-[var(--color-text-muted)] text-white transition-all duration-200 cursor-pointer disabled:cursor-default shadow-sm"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
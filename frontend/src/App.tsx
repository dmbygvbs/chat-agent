import { useState, useEffect, useCallback, useRef } from "react";
import { Conversation, ModelInfo } from "./types";
import { api } from "./services/api";
import { Sidebar } from "./components/Sidebar";
import { ChatWindow } from "./components/ChatWindow";
import { DocumentUpload } from "./components/DocumentUpload";
import { type Settings, type Theme } from "./components/SettingsPanel";

export type View = "chat" | "documents";

function loadSettings(): Settings {
  try {
    const raw = localStorage.getItem("chatagent-settings");
    if (raw) {
      const parsed = JSON.parse(raw);
      return {
        theme: (["dark-slate","dark-noir","dark-navy","light-classic","light-warm"].includes(parsed.theme) ? parsed.theme : "dark-slate") as Theme,
        fontSize: typeof parsed.fontSize === "number" && parsed.fontSize >= 12 && parsed.fontSize <= 20 ? parsed.fontSize : 16,
      };
    }
  } catch {}
  return { theme: "dark-slate", fontSize: 16 };
}

function applySettings(s: Settings) {
  document.documentElement.setAttribute("data-theme", s.theme);
  document.documentElement.style.setProperty("--font-size-base", s.fontSize + "px");
}

export default function App() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selectedModel, setSelectedModel] = useState("deepseek-chat");
  const [view, setView] = useState<View>("chat");
  const [sidebarWidth, setSidebarWidth] = useState(280);
  const [settings, setSettings] = useState<Settings>(loadSettings);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const dragging = useRef(false);

  useEffect(() => {
    applySettings(settings);
    localStorage.setItem("chatagent-settings", JSON.stringify(settings));
  }, [settings]);

  const loadConversations = useCallback(async () => {
    try { setConversations(await api.listConversations()); } catch {}
  }, []);

  useEffect(() => { loadConversations(); }, [loadConversations]);
  useEffect(() => { api.getModels().then(setModels).catch(() => {}); }, []);

  useEffect(() => {
    const mm = (e: MouseEvent) => { if (dragging.current) setSidebarWidth(Math.max(200, Math.min(480, e.clientX))); };
    const mu = () => { dragging.current = false; document.body.style.cursor = ""; document.body.style.userSelect = ""; };
    window.addEventListener("mousemove", mm);
    window.addEventListener("mouseup", mu);
    return () => { window.removeEventListener("mousemove", mm); window.removeEventListener("mouseup", mu); };
  }, []);

  const handleNewChat = async () => {
    try {
      const conv = await api.createConversation(undefined, selectedModel);
      setConversations((p) => [conv, ...p]);
      setActiveConvId(conv.id);
      setView("chat");
    } catch {}
  };

  const handleDeleteConv = async (id: string) => {
    await api.deleteConversation(id);
    setConversations((p) => p.filter((c) => c.id !== id));
    if (activeConvId === id) setActiveConvId(null);
  };

  const handleConvCreated = (id: string) => {
    setActiveConvId(id);
    loadConversations();
  };

  return (
    <div className="flex h-screen">
      <Sidebar
        width={sidebarWidth}
        conversations={conversations}
        activeConvId={activeConvId}
        view={view}
        onSelectConv={(id) => { setActiveConvId(id); setView("chat"); }}
        onDeleteConv={handleDeleteConv}
        onNewChat={handleNewChat}
        onViewChange={setView}
      />
      <div
        onMouseDown={() => { dragging.current = true; document.body.style.cursor = "col-resize"; document.body.style.userSelect = "none"; }}
        className="w-[2px] bg-transparent hover:bg-[var(--color-accent)] cursor-col-resize shrink-0 transition-colors relative group"
      >
        <div className="absolute inset-y-0 -left-1 -right-1" />
      </div>
      <main className="flex-1 flex flex-col min-w-0">
        {view === "chat" ? (
          <ChatWindow
            convId={activeConvId}
            models={models}
            selectedModel={selectedModel}
            onModelChange={setSelectedModel}
            onNewChat={handleNewChat}
            onConvUpdated={loadConversations}
            onConvCreated={handleConvCreated}
            settings={settings}
            onSettingsChange={setSettings}
            settingsOpen={settingsOpen}
            onToggleSettings={() => setSettingsOpen(v => !v)}
          />
        ) : (
          <DocumentUpload onBack={() => setView("chat")} />
        )}
      </main>
    </div>
  );
}

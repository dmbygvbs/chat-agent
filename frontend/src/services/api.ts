import { Conversation, ConversationDetail, Message, ModelInfo, Document } from "../types";

const BASE = "/api";

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export const api = {
  // Models
  getModels: () => request<ModelInfo[]>("/models"),

  // Conversations
  createConversation: (title?: string, modelId?: string) =>
    request<Conversation>("/conversations", {
      method: "POST",
      body: JSON.stringify({ title: title || "新对话", model_id: modelId || "gpt-4o-mini" }),
    }),

  listConversations: () => request<Conversation[]>("/conversations"),

  getConversation: (id: string) => request<ConversationDetail>(`/conversations/${id}`),

  deleteConversation: (id: string) =>
    request<{ success: boolean }>(`/conversations/${id}`, { method: "DELETE" }),

  // Chat (non-streaming)
  sendMessage: (conversationId: string, message: string, modelId: string) =>
    request<Message>("/chat", {
      method: "POST",
      body: JSON.stringify({
        conversation_id: conversationId,
        message,
        model_id: modelId,
      }),
    }),

  // Documents
  uploadDocument: async (file: File): Promise<Document> => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${BASE}/documents/upload`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  },

  listDocuments: () => request<Document[]>("/documents"),

  deleteDocument: (id: string) =>
    request<{ success: boolean }>(`/documents/${id}`, { method: "DELETE" }),
};

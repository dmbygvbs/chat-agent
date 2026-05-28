import { useCallback, useRef, useState } from "react";
import { fetchChatStream, parseSSE, uploadFile, type FileInfo } from "../lib/api";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  attachedFiles?: string[];
}

let _msgId = 0;
function nextId(): string {
  return String(++_msgId);
}

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [streaming, setStreaming] = useState(false);
  const conversationIdRef = useRef<string | null>(null);

  const sendMessage = useCallback(
    async (text: string, files?: File[]) => {
      // 先上传文件
      let fileTexts: FileInfo[] = [];
      if (files?.length) {
        const results = await Promise.allSettled(
          files.map((f) => uploadFile(f)),
        );
        fileTexts = results
          .filter(
            (r): r is PromiseFulfilledResult<FileInfo> =>
              r.status === "fulfilled",
          )
          .map((r) => r.value);
      }

      const filenames = fileTexts.map((f) => f.filename);
      const userMsg: Message = {
        id: nextId(),
        role: "user",
        content: text,
        attachedFiles: filenames.length > 0 ? filenames : undefined,
      };
      const assistantMsg: Message = {
        id: nextId(),
        role: "assistant",
        content: "",
      };

      setMessages((prev) => [...prev, userMsg, assistantMsg]);
      setStreaming(true);

      try {
        const reader = await fetchChatStream(
          text,
          conversationIdRef.current,
          fileTexts.length > 0 ? fileTexts : undefined,
        );

        for await (const sse of parseSSE(reader)) {
          if (sse.event === "chunk") {
            setMessages((prev) => {
              const updated = [...prev];
              const last = updated[updated.length - 1];
              if (last && last.role === "assistant") {
                updated[updated.length - 1] = {
                  ...last,
                  content: last.content + sse.data,
                };
              }
              return updated;
            });
          } else if (sse.event === "done") {
            try {
              const parsed = JSON.parse(sse.data);
              conversationIdRef.current = parsed.conversation_id;
            } catch {
              // ignore
            }
          }
        }
      } catch {
        setMessages((prev) => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last && last.role === "assistant") {
            updated[updated.length - 1] = {
              ...last,
              content: last.content || "请求失败，请稍后重试。",
            };
          }
          return updated;
        });
      } finally {
        setStreaming(false);
      }
    },
    [],
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
    conversationIdRef.current = null;
  }, []);

  return { messages, streaming, sendMessage, clearMessages };
}

import { useRef, useCallback } from "react";

interface UseWebSocketOptions {
  onToken: (token: string) => void;
  onDone: (ragUsed: boolean) => void;
  onError: (err: string) => void;
}

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const sentRef = useRef(false);
  const doneRef = useRef(false);

  const connect = useCallback(
    (convId: string, options: UseWebSocketOptions) => {
      wsRef.current?.close();
      wsRef.current = null;
      sentRef.current = false;
      doneRef.current = false;

      const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
      const wsUrl = `${protocol}//${window.location.host}/api/ws/chat/${convId}`;
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => { wsRef.current = ws; };

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === "token") options.onToken(data.content);
        else if (data.type === "done") {
          if (doneRef.current) return;
          doneRef.current = true;
          options.onDone(data.rag_used || false);
        } else if (data.type === "error") {
          if (doneRef.current) return;
          doneRef.current = true;
          options.onError(data.content);
        }
      };

      ws.onerror = () => {
        if (doneRef.current) return;
        doneRef.current = true;
        options.onError("WebSocket 连接失败，请确认后端服务已启动");
      };
      ws.onclose = () => { wsRef.current = null; };

      return ws;
    },
    []
  );

  const send = useCallback((message: string, modelId: string) => {
    if (sentRef.current) return;
    const trySend = () => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        sentRef.current = true;
        wsRef.current.send(JSON.stringify({ message, model_id: modelId }));
        return true;
      }
      return false;
    };
    if (!trySend()) {
      let attempts = 0;
      const interval = setInterval(() => {
        attempts++;
        if (trySend() || attempts > 30) clearInterval(interval);
      }, 100);
    }
  }, []);

  const disconnect = useCallback(() => {
    wsRef.current?.close();
    wsRef.current = null;
  }, []);

  return { connect, send, disconnect };
}
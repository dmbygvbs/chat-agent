const BASE = "/chat";

export interface SSEMessage {
  event: string;
  data: string;
}

export interface FileInfo {
  filename: string;
  text?: string;
  image_base64?: string;
  image_mime?: string;
}

/** POST /chat/upload，上传单个文件并获取提取文本/图片 */
export async function uploadFile(file: File): Promise<FileInfo> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE}/upload`, { method: "POST", body: form });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error((err as { detail?: string }).detail || `Upload error: ${res.status}`);
  }
  return res.json();
}

/** POST /chat/stream，返回 ReadableStream 用于解析 SSE */
export async function fetchChatStream(
  message: string,
  conversationId: string | null,
  files?: FileInfo[],
): Promise<ReadableStreamDefaultReader<Uint8Array>> {
  const res = await fetch(`${BASE}/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      conversation_id: conversationId,
      message,
      files: files?.length ? files : undefined,
    }),
  });

  if (!res.ok) {
    throw new Error(`Chat API error: ${res.status}`);
  }

  return res.body!.getReader();
}

/** 解析 SSE 字节流为事件对象 */
export async function* parseSSE(
  reader: ReadableStreamDefaultReader<Uint8Array>,
): AsyncGenerator<SSEMessage> {
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    let eventType = "";
    let dataContent = "";

    for (const raw of lines) {
      const line = raw.endsWith("\r") ? raw.slice(0, -1) : raw;
      if (line === "") {
        if (eventType) {
          yield { event: eventType, data: dataContent };
          eventType = "";
          dataContent = "";
        }
      } else if (line.startsWith("event: ")) {
        eventType = line.slice(7);
      } else if (line.startsWith("data: ")) {
        dataContent = line.slice(6);
      }
    }
  }
}

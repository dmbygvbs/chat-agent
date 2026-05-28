import { useRef, useState, type ChangeEvent, type KeyboardEvent } from "react";

const ACCEPT = [
  ".txt", ".md", ".pdf", ".docx",
  ".py", ".js", ".ts", ".json", ".csv", ".html", ".css", ".sql",
  ".xml", ".yaml", ".yml", ".log",
  ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp",
].join(",");

function isImage(name: string): boolean {
  return /\.(png|jpe?g|gif|webp|bmp)$/i.test(name);
}

interface Props {
  onSend: (text: string, files?: File[]) => void;
  disabled: boolean;
}

export function ChatInput({ onSend, disabled }: Props) {
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [files, setFiles] = useState<File[]>([]);
  // 图片预览 URL 缓存
  const previewsRef = useRef<Map<File, string>>(new Map());
  const [, _render] = useState(0);

  const handleSend = () => {
    const text = inputRef.current?.value.trim();
    if ((!text && files.length === 0) || disabled) return;
    onSend(text || "", files.length > 0 ? files : undefined);
    if (inputRef.current) {
      inputRef.current.value = "";
      inputRef.current.style.height = "auto";
    }
    // 清理预览
    previewsRef.current.forEach((url) => URL.revokeObjectURL(url));
    previewsRef.current.clear();
    setFiles([]);
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles((prev) => [...prev, ...Array.from(e.target.files!)]);
      _render((n) => n + 1);
    }
    e.target.value = "";
  };

  const removeFile = (idx: number) => {
    setFiles((prev) => {
      const f = prev[idx];
      if (f) {
        const url = previewsRef.current.get(f);
        if (url) {
          URL.revokeObjectURL(url);
          previewsRef.current.delete(f);
        }
      }
      return prev.filter((_, i) => i !== idx);
    });
  };

  const autoResize = () => {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  };

  return (
    <div className="border-t border-gray-200 bg-white p-4">
      {/* 已选文件列表 */}
      {files.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {files.map((f, i) => {
            const img = isImage(f.name);
            if (img && !previewsRef.current.has(f)) {
              previewsRef.current.set(f, URL.createObjectURL(f));
            }
            return (
              <span
                key={i}
                className="inline-flex items-center gap-1.5 rounded-lg bg-blue-50 px-2 py-1 text-xs text-blue-700 group"
              >
                {img && previewsRef.current.has(f) && (
                  <img
                    src={previewsRef.current.get(f)}
                    alt={f.name}
                    className="h-8 w-8 rounded object-cover"
                  />
                )}
                <span className="max-w-[160px] truncate">{f.name}</span>
                <button
                  onClick={() => removeFile(i)}
                  className="ml-0.5 text-blue-400 hover:text-blue-600 font-medium"
                >
                  x
                </button>
              </span>
            );
          })}
        </div>
      )}

      <div className="flex items-end gap-2">
        {/* 上传按钮 */}
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={disabled}
          className="shrink-0 rounded-xl border border-gray-300 p-3 text-gray-500 hover:bg-gray-50 disabled:opacity-50 transition-colors"
          title="上传文件或图片"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
          </svg>
        </button>

        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          onChange={handleFileChange}
          multiple
          accept={ACCEPT}
        />

        <textarea
          ref={inputRef}
          className="flex-1 resize-none rounded-xl border border-gray-300 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent max-h-[200px]"
          rows={1}
          placeholder="输入消息，Enter 发送，Shift+Enter 换行"
          onKeyDown={handleKeyDown}
          onInput={autoResize}
          disabled={disabled}
        />
        <button
          onClick={handleSend}
          disabled={disabled}
          className="shrink-0 rounded-xl bg-blue-600 px-5 py-3 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          发送
        </button>
      </div>
    </div>
  );
}

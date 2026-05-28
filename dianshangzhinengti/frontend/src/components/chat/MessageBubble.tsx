import type { Message } from "../../hooks/useChat";

function renderContent(text: string) {
  // 简单 Markdown：处理 **粗体** 和换行
  const segments = text.split(/(\*\*[^*]+\*\*)/g);
  return segments.map((seg, i) => {
    if (seg.startsWith("**") && seg.endsWith("**")) {
      return (
        <strong key={i} className="font-semibold">
          {seg.slice(2, -2)}
        </strong>
      );
    }
    return <span key={i}>{seg}</span>;
  });
}

interface Props {
  message: Message;
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
          isUser
            ? "bg-blue-600 text-white rounded-br-md"
            : "bg-gray-100 text-gray-900 rounded-bl-md"
        }`}
      >
        {/* 附件标签 */}
        {message.attachedFiles && message.attachedFiles.length > 0 && (
          <div className="flex flex-wrap gap-1 mb-2">
            {message.attachedFiles.map((name, i) => (
              <span
                key={i}
                className={`inline-block rounded px-2 py-0.5 text-xs ${
                  isUser
                    ? "bg-blue-500 text-blue-100"
                    : "bg-gray-200 text-gray-600"
                }`}
              >
                {name}
              </span>
            ))}
          </div>
        )}
        {message.content
          ? renderContent(message.content)
          : <span className="text-gray-400">思考中...</span>}
      </div>
    </div>
  );
}

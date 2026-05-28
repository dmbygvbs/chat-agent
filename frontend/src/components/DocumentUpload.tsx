import { useState, useEffect, useRef } from "react";
import { Document as DocType } from "../types";
import { api } from "../services/api";

export function DocumentUpload({ onBack }: { onBack: () => void }) {
  const [documents, setDocuments] = useState<DocType[]>([]);
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = async () => { try { setDocuments(await api.listDocuments()); } catch {} };
  useEffect(() => { load(); }, []);

  const handleFile = async (file: File) => {
    setUploading(true);
    try { await api.uploadDocument(file); await load(); } catch { alert("上传失败"); }
    setUploading(false);
    if (fileRef.current) fileRef.current.value = "";
  };

  const formatSize = (b: number) => b < 1024 ? `${b} B` : b < 1048576 ? `${(b/1024).toFixed(1)} KB` : `${(b/1048576).toFixed(1)} MB`;

  return (
    <div className="flex-1 flex flex-col min-h-0">
      <div className="px-4 py-2 border-b border-[var(--color-border-subtle)] flex items-center gap-3 shrink-0">
        <button onClick={onBack} className="text-[var(--color-text-muted)] hover:text-[var(--color-text)] cursor-pointer transition-colors p-1">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 18 9 12 15 6"/></svg>
        </button>
        <span className="text-[0.8em] font-semibold">知识库</span>
      </div>

      <div className="flex-1 overflow-y-auto">
        <div className="max-w-[640px] mx-auto p-4 space-y-4">
          <div
            onDragOver={e => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={e => { e.preventDefault(); setDragOver(false); const f = e.dataTransfer.files?.[0]; if (f) handleFile(f); }}
            onClick={() => fileRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors ${
              dragOver ? "border-[var(--color-accent)] bg-[var(--color-accent-muted)]" : "border-[var(--color-border)] hover:border-[var(--color-border-light)]"
            }`}
          >
            <input ref={fileRef} type="file" accept=".pdf,.txt,.md,.docx" onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f); }} className="hidden" disabled={uploading} />
            {uploading ? (
              <p className="text-[0.75em] text-[var(--color-text-secondary)]">上传处理中...</p>
            ) : (
              <>
                <p className="text-[0.75em] font-medium mb-1">上传文档到知识库</p>
                <p className="text-[0.65em] text-[var(--color-text-muted)]">拖拽文件到此处或点击选择 · 支持 PDF / TXT / MD / DOCX</p>
              </>
            )}
          </div>

          {documents.length === 0 ? (
            <p className="text-center text-[0.75em] text-[var(--color-text-muted)] py-8">暂无文档</p>
          ) : (
            documents.map(doc => (
              <div key={doc.id} className="flex items-center gap-3 bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg px-4 py-3 group">
                <div className="flex-1 min-w-0">
                  <p className="text-[0.75em] font-medium truncate">{doc.original_name}</p>
                  <div className="flex gap-3 mt-0.5">
                    <span className="text-[0.6em] text-[var(--color-text-muted)]">{formatSize(doc.file_size)}</span>
                    <span className="text-[0.6em] text-[var(--color-text-muted)]">{doc.chunk_count} 片段</span>
                    <span className={`text-[0.6em] ${doc.status === "ready" ? "text-green-400" : doc.status === "error" ? "text-red-400" : "text-yellow-400"}`}>
                      {doc.status === "ready" ? "就绪" : doc.status === "error" ? "失败" : "处理中"}
                    </span>
                  </div>
                </div>
                <button onClick={() => { api.deleteDocument(doc.id); setDocuments(p => p.filter(d => d.id !== doc.id)); }}
                  className="opacity-0 group-hover:opacity-100 text-[0.65em] text-[var(--color-text-muted)] hover:text-[var(--color-danger)] cursor-pointer transition-all">删除</button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

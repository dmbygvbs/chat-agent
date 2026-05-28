# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

智能聊天助手 (Smart Chat Assistant) — a full-stack LLM-powered chat application. React 19 frontend talks to a Python FastAPI backend, which proxies requests to the DeepSeek API with streaming SSE responses.

## Commands

### Backend (`backend/`)
```bash
cd backend
# Install dependencies (uv required)
uv sync
# Start dev server (hot reload on :8000)
python run.py
```

### Frontend (`frontend/`)
```bash
cd frontend
npm install
npm run dev         # Vite dev server on :5173
npm run build       # TypeScript check + production build
npm run lint        # ESLint
```

## Architecture

```
Browser (React 19 + Tailwind CSS 4)
  → Vite dev proxy (/chat → localhost:8000)
    → FastAPI (Python, async)
      → AsyncOpenAI client → DeepSeek API (streaming)
```

**Frontend** calls the backend, never the DeepSeek API directly. SSE streaming is handled manually via `parseSSE()` because the native `EventSource` API doesn't support POST requests.

**Backend** is a single FastAPI app with two endpoints:
- `POST /chat/upload` — extract text from a file (PDF, DOCX, code, images)
- `POST /chat/stream` — SSE streaming chat

## Key design decisions

### SSE streaming (not WebSocket)
The backend uses `sse-starlette`'s `EventSourceResponse` wrapping an async generator. The frontend uses `fetch` + `ReadableStream` + a custom `parseSSE()` parser in [frontend/src/lib/api.ts](frontend/src/lib/api.ts) because SSE uses `\r\n` line endings and requires careful buffer handling.

### File upload flow
Files are uploaded individually via `POST /chat/upload` _before_ the chat request. The extracted text (or base64 for images) is then embedded in the `POST /chat/stream` JSON body. File parsing is suffix-based in [backend/app/services/file_service.py](backend/app/services/file_service.py) — text files try UTF-8 first, fall back to GBK.

### Conversation storage
Conversations are stored in an in-memory `dict[str, list[dict]]` keyed by `conversation_id` (see [backend/app/api/chat.py](backend/app/api/chat.py#L15)). No persistence, no database. Each conversation_id gets its own sliding message history with a system prompt prepended.

### Model selection
`_choose_model()` in [backend/app/services/llm_service.py](backend/app/services/llm_service.py#L13) auto-detects whether the message list contains images and switches to `DEEPSEEK_VISION_MODEL` if configured. Otherwise falls through to `deepseek-chat`.

### Frontend state
The `useChat` hook in [frontend/src/hooks/useChat.ts](frontend/src/hooks/useChat.ts) owns all chat state (messages array, streaming flag, conversation_id). `sendMessage` uploads files concurrently with `Promise.allSettled` (failing files are silently dropped), then streams the response token by token.

## Configuration

Backend config lives in `backend/.env` (never commit). The `Settings` class in [backend/app/config.py](backend/app/config.py) reads from `.env` via `pydantic-settings`:

| Variable | Default | Purpose |
|---|---|---|
| `DEEPSEEK_API_KEY` | (required) | DeepSeek API key |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | API base URL |
| `DEEPSEEK_MODEL` | `deepseek-chat` | Default chat model |
| `DEEPSEEK_VISION_MODEL` | (empty) | Visual model; empty = no image support |

## Tech stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn, sse-starlette, openai SDK, PyPDF2, python-docx, pydantic-settings
- **Frontend**: React 19, TypeScript 6, Vite 8, Tailwind CSS 4, lucide-react
- **LLM**: DeepSeek V3 (deepseek-chat) via OpenAI-compatible API
- **Package managers**: uv (Python), npm (Node)

"""生成智能聊天助手技术说明书 Word 文档。"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

OUTPUT = r"D:\xiangmu\xiaochengxu\智能聊天助手-技术说明书.docx"

doc = Document()

# ── 全局样式 ──
style = doc.styles["Normal"]
style.font.name = "Microsoft YaHei"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.35
# 设置中文字体
style.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

for level in range(1, 4):
    hs = doc.styles[f"Heading {level}"]
    hs.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    hs.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")


def add_code_block(doc, text: str):
    """添加代码块（灰色背景段落）。"""
    for line in text.strip().split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        # 灰色背景
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5" w:val="clear"/>')
        p.paragraph_format.element.get_or_add_pPr().append(shading)


def add_table(doc, headers: list[str], rows: list[list[str]], col_widths=None):
    """添加格式化表格。"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # 表头
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(10)
    # 数据行
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = str(val)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)
    doc.add_paragraph()  # spacing after table


# ═══════════════════════════════════════════
# 封面 / 标题
# ═══════════════════════════════════════════
title = doc.add_heading("智能聊天助手", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("技术说明书 v1.0")
run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run("基于大模型（LLM）的通用智能对话系统\n").font.size = Pt(12)
info.add_run("支持流式对话 · 文件分析 · 图片上传\n").font.size = Pt(12)
info.add_run(f"生成日期：2026-05-24").font.size = Pt(11)

doc.add_page_break()

# ═══════════════════════════════════════════
# 1. 项目概述
# ═══════════════════════════════════════════
doc.add_heading("1. 项目概述", level=1)
doc.add_paragraph(
    "智能聊天助手是一款基于大语言模型（LLM）的通用 Web 对话应用。"
    "用户可以通过浏览器与 AI 进行自然语言交流，获得专业、准确的回答。"
    "系统采用前后端分离架构，支持流式对话、多轮上下文记忆、文件上传分析和图片上传等功能。"
)
doc.add_heading("核心能力", level=2)
capabilities = [
    ("流式对话", "基于 SSE（Server-Sent Events）协议，实现打字机式逐字回复，用户无需等待完整响应即可开始阅读。"),
    ("多轮上下文记忆", "按会话（conversation_id）维护对话历史，LLM 可结合上文理解用户意图，支持连续追问。"),
    ("文件上传分析", "支持 txt、md、pdf、docx、代码文件等十余种格式，上传后自动提取文本内容，LLM 基于文件内容回答问题。"),
    ("图片上传", "支持 png、jpg、gif 等常见图片格式，上传后转为 base64 编码。可扩展对接视觉模型实现图片理解。"),
    ("防胡言乱语", "通过精心设计的 System Prompt 约束模型行为，要求基于事实回答，不确定时如实说明，严禁编造数据。"),
]
for name, desc in capabilities:
    p = doc.add_paragraph()
    run = p.add_run(f"{name}：")
    run.font.bold = True
    p.add_run(desc)

# ═══════════════════════════════════════════
# 2. 系统架构
# ═══════════════════════════════════════════
doc.add_heading("2. 系统架构", level=1)

doc.add_heading("2.1 整体架构", level=2)
doc.add_paragraph(
    "系统采用经典的前后端分离架构。浏览器端为 React 单页应用（SPA），"
    "通过 Vite 开发服务器代理将 API 请求转发至 Python FastAPI 后端，"
    "后端集成 DeepSeek 大模型提供智能对话能力。"
)
add_code_block(doc, """┌─────────────────────────────────────────────────────┐
│                   浏览器 (Browser)                    │
│   React 19 + TypeScript + Tailwind CSS              │
│   ┌──────────┐ ┌──────────┐ ┌───────────────────┐  │
│   │ ChatPanel│ │ ChatInput│ │ MessageBubble     │  │
│   └──────────┘ └──────────┘ └───────────────────┘  │
│          SSE EventSource (POST /chat/stream)        │
└──────────────────────┬──────────────────────────────┘
                       │  HTTP + SSE
┌──────────────────────┴──────────────────────────────┐
│               Vite Dev Server (:5173)                │
│           Proxy /chat → localhost:8000               │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────┐
│              FastAPI Backend (:8000)                  │
│  ┌─────────────┐  ┌──────────────┐                 │
│  │ /chat/upload│  │ /chat/stream │                 │
│  │ 文件解析     │  │ SSE 流式生成  │                 │
│  └─────────────┘  └──────┬───────┘                 │
│                          │                          │
│  ┌───────────────────────┴─────────────────────┐   │
│  │         LLM Service (llm_service.py)         │   │
│  │    AsyncOpenAI → DeepSeek API (流式)         │   │
│  └─────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────┘
                       │  HTTPS
┌──────────────────────┴──────────────────────────────┐
│          DeepSeek API (api.deepseek.com)             │
│          Model: deepseek-chat (V3)                   │
│          OpenAI-compatible interface                 │
└─────────────────────────────────────────────────────┘""")

doc.add_heading("2.2 请求流程", level=2)
doc.add_paragraph(
    "一次典型的对话请求流程如下："
)
steps = [
    "用户在浏览器输入框键入消息，点击发送（或按 Enter）。",
    "前端 useChat Hook 收集用户消息和已上传文件信息，构造 JSON 请求体。",
    "通过 fetch API 发送 POST 请求到 /chat/stream，接收 ReadableStream。",
    "SSE 解析器（parseSSE）逐字节读取响应，按 SSE 协议解析 event 和 data。",
    "每收到一个 chunk 事件，将文本追加到界面最后一条 assistant 消息，实现打字机效果。",
    "收到 done 事件后保存 conversation_id，用于下一轮对话的上下文关联。",
    "后端 FastAPI 收到请求后，将 system prompt + 历史消息 + 用户消息（含文件内容）拼接后调用 DeepSeek API。",
    "DeepSeek 流式返回 token，后端通过 SSE 逐 token 推送给前端。",
]
for i, step in enumerate(steps, 1):
    doc.add_paragraph(f"{i}. {step}")

# ═══════════════════════════════════════════
# 3. 技术栈
# ═══════════════════════════════════════════
doc.add_heading("3. 技术栈", level=1)

doc.add_heading("3.1 后端技术栈", level=2)
add_table(doc,
    ["技术", "版本", "用途", "选型理由"],
    [
        ["Python", "3.14", "运行环境", "LLM / AI 生态以 Python 为主，库支持最完善"],
        ["FastAPI", "≥0.110", "Web 框架", "原生 async/await，自动生成 OpenAPI 文档，Pydantic v2 类型校验"],
        ["Uvicorn", "≥0.29", "ASGI 服务器", "FastAPI 官方推荐，支持热重载开发模式"],
        ["sse-starlette", "3.4", "SSE 流式传输", "服务器推送事件（Server-Sent Events），支持异步生成器，比 WebSocket 更轻量"],
        ["openai", "≥1.30", "LLM SDK", "OpenAI 兼容接口，同时支持 DeepSeek 等第三方模型"],
        ["python-dotenv", "≥1.0", "环境变量管理", "从 .env 文件加载配置，API Key 等敏感信息不入版本控制"],
        ["pydantic-settings", "≥2.0", "配置管理", "类型安全的 Settings 类，自动从环境变量/.env 读取并校验"],
        ["PyPDF2", "latest", "PDF 解析", "纯 Python 实现，无需系统依赖，提取 PDF 文本内容"],
        ["python-docx", "latest", "DOCX 解析", "读取 Word 文档段落文本"],
        ["python-multipart", "latest", "文件上传", "FastAPI UploadFile 的文件解析依赖"],
        ["Pillow", "latest", "图片处理", "Python 图像处理标准库，验证图片格式、生成缩略图"],
        ["uv", "latest", "包管理器", "Rust 实现，安装速度比 pip 快 10-100 倍"],
    ]
)

doc.add_heading("3.2 前端技术栈", level=2)
add_table(doc,
    ["技术", "版本", "用途", "选型理由"],
    [
        ["TypeScript", "5.x", "类型系统", "编译期类型检查，减少运行时错误，提升代码可维护性"],
        ["React", "19", "UI 框架", "函数组件 + Hooks，组件化开发，生态最丰富"],
        ["Vite", "8", "构建工具", "基于 ESM 的秒级冷启动，HMR 热模块替换，开发体验极佳"],
        ["Tailwind CSS", "4", "样式框架", "原子化 CSS 类，零运行时开销，设计系统一致"],
        ["class-variance-authority", "latest", "样式变体", "类型安全的组件样式变体定义，与 Tailwind 深度集成"],
        ["clsx", "latest", "类名拼接", "轻量级 className 条件拼接工具，替代模板字符串"],
        ["tailwind-merge", "latest", "类名合并", "智能合并 Tailwind 类名，自动解决样式冲突"],
        ["lucide-react", "latest", "图标库", "开源 SVG 图标，按需导入，Tree-shaking 友好"],
    ]
)

doc.add_heading("3.3 LLM 服务", level=2)
add_table(doc,
    ["项目", "说明"],
    [
        ["模型", "DeepSeek V3 (deepseek-chat)"],
        ["调用方式", "OpenAI 兼容 API（Base URL: https://api.deepseek.com）"],
        ["流式传输", "SSE (Server-Sent Events)，服务端逐 token 推送"],
        ["上下文管理", "滑动窗口，内存存储，每个 conversation_id 独立维护"],
        ["System Prompt", "中文约束，要求基于事实回答，不确定时如实说明，严禁编造"],
        ["视觉支持", "可选配置 deepseek_vision_model，未配置时图片优雅降级提示"],
    ]
)

# ═══════════════════════════════════════════
# 4. 核心功能
# ═══════════════════════════════════════════
doc.add_heading("4. 核心功能", level=1)

doc.add_heading("4.1 流式对话", level=2)
doc.add_paragraph(
    "系统采用 SSE（Server-Sent Events）协议实现流式对话。"
    "与传统的「请求-等待-完整响应」模式不同，SSE 允许服务端在生成过程中持续推送数据，"
    "前端逐字渲染，用户无需等待即可开始阅读。"
)
doc.add_paragraph("技术要点：")
for item in [
    "后端使用 sse-starlette 的 EventSourceResponse 包装异步生成器",
    "DeepSeek API 开启 stream=True，每次 yield 一个 token",
    "前端使用 fetch + ReadableStream 消费 SSE 流（EventSource 不支持 POST）",
    "自定义 parseSSE 解析器处理 \\r\\n 换行符的兼容问题",
    "打字机效果：收到 chunk 事件后 append 到消息尾部，React setState 触发重渲染",
]:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("4.2 文件上传分析", level=2)
doc.add_paragraph(
    "支持上传文档和代码文件，系统自动提取文本内容后交由 LLM 分析。"
)
doc.add_paragraph("支持的文件格式：")
doc.add_paragraph(
    "txt, md, pdf, docx, py, js, ts, json, csv, html, css, sql, xml, yaml, yml, log, cfg, ini, toml",
    style="List Bullet"
)
doc.add_paragraph("处理流程：")
for item in [
    "用户在输入框点击回形针按钮选择文件（支持多选）",
    "前端展示已选文件名和图片缩略图预览",
    "点击发送时，先将每个文件上传到 POST /chat/upload",
    "后端根据文件后缀分发解析器：纯文本（UTF-8/GBK 解码）、PDF（PyPDF2 逐页提取）、DOCX（python-docx 逐段提取）",
    "解析结果（文本或 base64）返回前端",
    "前端将文件内容嵌入请求的 files 字段，与用户消息一同发送到 /chat/stream",
    "LLM 在上下文中看到文件内容，基于文件回答用户问题",
]:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("4.3 图片上传", level=2)
doc.add_paragraph(
    "支持上传常见图片格式（png, jpg, jpeg, gif, webp, bmp），"
    "上传后转为 base64 编码。"
)
doc.add_paragraph("当前限制与扩展方向：")
for item in [
    "DeepSeek V3 (deepseek-chat) 为纯文本模型，不支持视觉输入",
    "上传图片时系统会告知用户当前模型无法直接识别图片内容",
    "可在 .env 中配置 DEEPSEEK_VISION_MODEL 切换至视觉模型",
    "后续可接入 DeepSeek-VL2 或其他多模态模型实现图片理解",
]:
    doc.add_paragraph(item, style="List Bullet")

# ═══════════════════════════════════════════
# 5. 项目目录结构
# ═══════════════════════════════════════════
doc.add_heading("5. 项目目录结构", level=1)
add_code_block(doc, """dianshangzhinengti/
├── backend/                       # Python 后端
│   ├── pyproject.toml             # 项目元数据与依赖声明
│   ├── .env                       # 环境变量（API Key 等敏感信息）
│   ├── run.py                     # 开发启动入口（uvicorn）
│   └── app/
│       ├── __init__.py
│       ├── main.py                # FastAPI 应用工厂，注册路由和 CORS 中间件
│       ├── config.py              # Pydantic Settings 配置类
│       ├── prompts.py             # System Prompt 定义
│       ├── api/
│       │   ├── __init__.py
│       │   └── chat.py            # 核心接口：/chat/upload 和 /chat/stream
│       ├── services/
│       │   ├── __init__.py
│       │   ├── llm_service.py     # LLM 调用封装（流式生成、视觉模型切换）
│       │   └── file_service.py    # 文件解析（文本/PDF/DOCX/图片编码）
│       └── schemas/
│           ├── __init__.py
│           └── chat.py            # Pydantic 请求/响应模型
│
├── frontend/                      # React 前端
│   ├── package.json               # Node 依赖声明
│   ├── vite.config.ts             # Vite 配置（Tailwind 插件 + API 代理）
│   ├── tsconfig.json              # TypeScript 配置
│   ├── index.html                 # HTML 入口
│   └── src/
│       ├── main.tsx               # React 应用入口
│       ├── App.tsx                # 根组件
│       ├── index.css              # Tailwind 全局样式 + 自定义滚动条
│       ├── lib/
│       │   └── api.ts             # API 客户端（uploadFile, fetchChatStream, parseSSE）
│       ├── hooks/
│       │   └── useChat.ts         # 聊天状态管理 Hook（消息列表、流式更新、文件上传）
│       └── components/
│           └── chat/
│               ├── ChatPanel.tsx  # 聊天主面板（消息列表 + 输入框 + 清空按钮）
│               ├── ChatInput.tsx  # 输入组件（文本输入 + 文件选择 + 图片预览）
│               └── MessageBubble.tsx # 消息气泡（用户/AI 样式 + Markdown 渲染）
│
└── .gitignore                     # Git 忽略规则""")

# ═══════════════════════════════════════════
# 6. 核心模块设计
# ═══════════════════════════════════════════
doc.add_heading("6. 核心模块设计", level=1)

doc.add_heading("6.1 SSE 解析器", level=2)
doc.add_paragraph(
    "前端文件：frontend/src/lib/api.ts — parseSSE() 函数"
)
doc.add_paragraph(
    "SSE（Server-Sent Events）协议使用 \\r\\n 作为换行符，"
    "一个事件由 event: 行、data: 行和空行（\\r\\n）分隔。"
    "最初实现中直接使用 split('\\n') 分割，导致每行末尾残留 \\r，"
    "空行判断 line === \"\" 永远不成立，事件永远不会被 yield，"
    "前端界面表现为「没有回答」。"
)
doc.add_paragraph("解决方案：")
doc.add_paragraph("对每行先去除末尾 \\r 再判断类型，空行时输出事件并重置状态。", style="List Bullet")
doc.add_paragraph("核心逻辑：")
add_code_block(doc, """async function* parseSSE(reader: ReadableStreamDefaultReader<Uint8Array>) {
  const decoder = new TextDecoder();
  let buffer = "";
  let eventType = "", dataContent = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\\n");
    buffer = lines.pop() || "";

    for (const raw of lines) {
      const line = raw.endsWith("\\r") ? raw.slice(0, -1) : raw;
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
}""")

doc.add_heading("6.2 LLM 流式调用", level=2)
doc.add_paragraph(
    "后端文件：backend/app/services/llm_service.py"
)
doc.add_paragraph(
    "封装 DeepSeek API 调用，使用 OpenAI 兼容的 AsyncOpenAI 客户端。"
    "核心设计点："
)
for item in [
    "异步生成器模式：async for + yield，每个 token 立即返回，不等待完整响应",
    "自动模型选择：检测消息中是否包含 image_url 类型的 content part，如有则使用视觉模型",
    "视觉模型通过 DEEPSEEK_VISION_MODEL 环境变量配置，未配置时保持纯文本模式",
    "使用同一个 AsyncOpenAI 客户端实例（模块级单例），复用 HTTP 连接",
]:
    doc.add_paragraph(item, style="List Bullet")

add_code_block(doc, """async def stream_chat(messages: list[dict]) -> AsyncIterator[str]:
    model = _choose_model(messages)  # 含图片且配置了视觉模型 → 切换
    response = await _client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
    )
    async for chunk in response:
        delta = chunk.choices[0].delta if chunk.choices else None
        if delta and delta.content:
            yield delta.content""")

doc.add_heading("6.3 文件解析", level=2)
doc.add_paragraph(
    "后端文件：backend/app/services/file_service.py"
)
doc.add_paragraph("设计要点：")
for item in [
    "按文件后缀（Path.suffix）分发到不同的解析器函数",
    "纯文本类：优先 UTF-8 解码，失败回退 GBK（兼容 Windows 中文文件）",
    "PDF：使用 PyPDF2.PdfReader，逐页调用 extract_text()",
    "DOCX：使用 python-docx.Document，逐段读取 paragraph.text",
    "图片：验证格式后 base64 编码，记录 MIME 类型",
    "FileExtractResult 统一返回类型，区分 text 和 image_base64",
    "文件大小限制：纯文本 50KB，图片 5MB",
    "解析结果为空时返回占位文本（如「PDF 文件中未提取到文字」），保证对话不中断",
]:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("6.4 前端聊天 Hook", level=2)
doc.add_paragraph(
    "前端文件：frontend/src/hooks/useChat.ts"
)
doc.add_paragraph(
    "useChat 是前端核心状态管理 Hook，管理消息列表、流式状态和会话 ID。"
)
doc.add_paragraph("sendMessage 执行流程：")
for item in [
    "接收用户文本和可选的 File[] 数组",
    "如果存在文件，先并发上传（Promise.allSettled），容错处理（失败的静默跳过）",
    "创建 userMsg（含附件文件名列表）和空的 assistantMsg，追加到消息列表",
    "调用 fetchChatStream() 建立 SSE 连接",
    "迭代 parseSSE()，每次收到 chunk 事件时更新最后一条 assistant 消息的 content（追加 token）",
    "收到 done 事件时提取 conversation_id 保存到 ref（用于多轮对话）",
    "异常时在最后一条消息中显示错误提示",
    "finally 中设置 streaming = false，恢复输入框可用状态",
]:
    doc.add_paragraph(item, style="List Bullet")

# ═══════════════════════════════════════════
# 7. API 接口文档
# ═══════════════════════════════════════════
doc.add_heading("7. API 接口文档", level=1)

doc.add_heading("7.1 接口列表", level=2)
add_table(doc,
    ["方法", "路径", "Content-Type", "说明"],
    [
        ["POST", "/chat/upload", "multipart/form-data", "上传文件，提取文本内容或图片 base64"],
        ["POST", "/chat/stream", "application/json", "SSE 流式对话（核心接口）"],
    ]
)

doc.add_heading("7.2 POST /chat/upload", level=2)
doc.add_paragraph("功能：上传单个文件，后端自动识别类型并提取内容。")
doc.add_paragraph("请求：")
add_code_block(doc, """POST /chat/upload
Content-Type: multipart/form-data

file: (binary)  # 字段名必须为 "file\"""")
doc.add_paragraph("响应（文本文件）：")
add_code_block(doc, """{
  "filename": "report.pdf",
  "text": "从 PDF 中提取的文本内容..."
}""")
doc.add_paragraph("响应（图片文件）：")
add_code_block(doc, """{
  "filename": "photo.png",
  "image_base64": "iVBORw0KGgo...",
  "image_mime": "image/png"
}""")
doc.add_paragraph("支持的文件类型：")
doc.add_paragraph(
    "文本类：txt, md, pdf, docx, py, js, ts, json, csv, html, css, sql, xml, yaml, yml, log, cfg, ini, toml\n"
    "图片类：png, jpg, jpeg, gif, webp, bmp"
)

doc.add_heading("7.3 POST /chat/stream", level=2)
doc.add_paragraph("功能：发送消息并接收 SSE 流式回复。支持携带文件内容。")
doc.add_paragraph("请求体：")
add_code_block(doc, """{
  "conversation_id": "uuid-string | null",
  "message": "用户输入的文本",
  "files": [
    {
      "filename": "report.pdf",
      "text": "文件提取的文本内容..."
    },
    {
      "filename": "photo.png",
      "image_base64": "iVBORw0KGgo...",
      "image_mime": "image/png"
    }
  ]
}""")
doc.add_paragraph("SSE 事件类型：")
add_table(doc,
    ["事件", "格式", "说明"],
    [
        ["chunk", 'data: <token文本>', "流式生成的文本片段，前端逐字追加显示"],
        ["done", 'data: {"conversation_id":"..."}', "生成完成，返回会话 ID 用于多轮对话"],
        ["（异常时）", 'data: <错误信息>', "LLM 调用失败时，chunk 事件推送错误文本"],
    ]
)
doc.add_paragraph("调用示例：")
add_code_block(doc, """// 新对话
fetch('/chat/stream', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    conversation_id: null,
    message: '你好，请介绍一下你自己'
  })
})

// 多轮对话（传入上次返回的 conversation_id）
fetch('/chat/stream', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    conversation_id: 'abc123...',
    message: '刚才你说的那个功能，能再详细讲讲吗？'
  })
})""")

# ═══════════════════════════════════════════
# 8. 部署与运行
# ═══════════════════════════════════════════
doc.add_heading("8. 部署与运行", level=1)

doc.add_heading("8.1 环境要求", level=2)
add_table(doc,
    ["依赖", "版本要求"],
    [
        ["Python", "3.10+"],
        ["Node.js", "18+"],
        ["npm", "9+"],
        ["uv（推荐）", "latest"],
        ["操作系统", "Windows / macOS / Linux"],
    ]
)

doc.add_heading("8.2 快速启动", level=2)
doc.add_paragraph("步骤 1：配置 API Key")
add_code_block(doc, """# 编辑 backend/.env 文件
DEEPSEEK_API_KEY=你的API Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
# 可选：视觉模型（如需图片理解能力）
# DEEPSEEK_VISION_MODEL=deepseek-vl2""")

doc.add_paragraph("步骤 2：安装后端依赖并启动")
add_code_block(doc, """cd backend
uv venv                  # 创建虚拟环境
source .venv/Scripts/activate  # Windows
uv pip install fastapi uvicorn sse-starlette openai python-dotenv pydantic-settings PyPDF2 python-docx python-multipart Pillow
python run.py            # 启动，默认监听 0.0.0.0:8000""")

doc.add_paragraph("步骤 3：安装前端依赖并启动")
add_code_block(doc, """cd frontend
npm install              # 安装依赖
npm run dev              # 启动开发服务器，默认监听 localhost:5173""")

doc.add_paragraph("步骤 4：访问应用")
doc.add_paragraph("打开浏览器，访问 http://localhost:5173，即可开始对话。")

doc.add_heading("8.3 生产部署建议", level=2)
for item in [
    "前端构建：npm run build，产出 dist/ 目录，部署到 Nginx 或 CDN",
    "后端部署：使用 gunicorn + uvicorn workers（Linux）或 Docker 容器化",
    "会话持久化：将内存中的 conversations 字典替换为 Redis",
    "API Key 安全：不要将 .env 文件提交到版本控制，生产环境使用环境变量注入",
    "HTTPS：生产环境必须启用 HTTPS，保护 API Key 和用户数据传输安全",
]:
    doc.add_paragraph(item, style="List Bullet")

# ═══════════════════════════════════════════
# 9. 扩展方向
# ═══════════════════════════════════════════
doc.add_heading("9. 扩展方向", level=1)

extensions = [
    ("知识库 RAG（检索增强生成）",
     "引入向量数据库（如 ChromaDB / pgvector）和嵌入模型（如 text2vec-large-chinese），"
     "将企业文档、平台规则等知识存入向量库。用户提问时先检索相关片段，再交由 LLM 生成回答，"
     "大幅提升专业领域回答的准确性，同时附带引用来源。"),
    ("用户认证与多租户隔离",
     "添加 JWT 登录认证，每个商家作为独立租户，数据通过 shop_id 隔离。"
     "支持多用户、多角色的权限管理。"),
    ("对话历史持久化",
     "引入 SQLite（MVP）或 PostgreSQL（生产），将会话记录、用户消息持久化存储。"
     "支持历史会话列表、搜索、导出等功能。"),
    ("多模态视觉模型支持",
     "配置视觉模型（如 DeepSeek-VL2、GPT-4o）后，实现图片内容识别与问答。"
     "支持「上传商品图 → 自动生成商品描述」「上传数据截图 → 提取并分析数据」等场景。"),
    ("数据分析与报表",
     "接入电商平台 API（淘宝、京东、拼多多等），拉取销售、订单、库存数据。"
     "通过 NL2SQL 或 Function Calling 实现自然语言数据查询。"
     "自动生成运营周报/月报，包含图表和文字分析。"),
    ("流式响应中断与重连",
     "添加 AbortController 支持用户中途停止生成。"
     "SSE 断线自动重连机制，提升网络不稳定场景下的体验。"),
    ("国际化（i18n）",
     "支持多语言界面和 System Prompt 切换，服务不同语言用户。"),
]
for title, desc in extensions:
    p = doc.add_paragraph()
    run = p.add_run(f"{title}：")
    run.font.bold = True
    p.add_run(desc)

# ── 页脚 ──
doc.add_paragraph()
doc.add_paragraph()
footer = doc.add_paragraph()
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run("— 文档完 —")
run.font.size = Pt(10)
run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

# ── 保存 ──
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
doc.save(OUTPUT)
print(f"文档已生成：{OUTPUT}")

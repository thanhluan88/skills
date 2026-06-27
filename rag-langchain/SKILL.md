---
name: rag-langchain
description: >-
  Local RAG with LangChain + Chroma under rag_langchain/: index PDF/MD/txt/xlsx, semantic search,
  ask via OpenAI or Ollama, MCP tools (search_docs/ask_docs), and canvas from Chroma or --read-pdf.
  Use when the user works with rag_langchain, Chroma index, rag_cli.py, MCP RAG, or generate_canvas_from_pdf.
---

# RAG LangChain (PMP vault)

## Layout

- Code: `rag_langchain/` (CLI, MCP server, `pdf_text_clean.py`, `generate_canvas_from_pdf.py`)
- Default DB: `rag_langchain/chroma_db`, collection `pmp-docs`
- Python: `rag_langchain/.venv` (Windows: `rag_langchain/.venv/Scripts/python.exe`)

Run commands from vault root `c:\MyWork\PMP` unless noted.

## CLI (`rag_langchain/rag_cli.py`)

**Argparse:** put **global** options (`--data-dir`, `--db-dir`, `--collection`, `--embed-model`, chunk options) **before** the subcommand (`build`, `search`, `ask`, `ask-local`).

Examples:

```bash
python rag_langchain/rag_cli.py --data-dir . --db-dir rag_langchain/chroma_db --collection pmp-docs build --force-clear
python rag_langchain/rag_cli.py --db-dir rag_langchain/chroma_db build --force-clear --pdf-file "path/to/file.pdf"
python rag_langchain/rag_cli.py search "query" --top-k 5
python rag_langchain/rag_cli.py ask-local "question" --top-k 6 --model qwen2.5:7b
```

- **build:** indexes `.md`, `.txt`, `.pdf`, `.xlsx` under `--data-dir` (skips `.cursor`, `.obsidian`, `rag_langchain`, `__pycache__`). PDFs use `pypdf` + `pdf_text_clean.clean_pdf_text`; splitter uses `add_start_index=True` for chunk order.
- **build --pdf-file:** index **only** that PDF (replaces collection content if used alone).
- **ask:** needs `OPENAI_API_KEY`.
- **ask-local:** needs Ollama running (`http://localhost:11434` by default).

## MCP (`rag_langchain/mcp_server/server.py`)

- Tools: `search_docs`, `ask_docs` (Ollama). Config: project `.mcp.json` or Claude Code MCP in `~/.claude.json`; env `RAG_WORKSPACE_ROOT` defaults to vault root.
- After dependency or config changes: restart Claude Code.

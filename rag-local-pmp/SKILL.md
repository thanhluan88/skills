---
name: rag-local-pmp
description: Use local PMP RAG tools via MCP (`search_docs`, `ask_docs`) to answer from indexed documents in C:\MyWork\PMP.
---

# RAG Local PMP (Global Skill)

Use this skill when the user wants answers grounded in local PMP documents, semantic search over indexed files, or RAG Q&A in Cursor chat.

## Prerequisites

- MCP server `rag-local-pmp` is configured globally in `C:\Users\LuanNT115\.cursor\mcp.json`.
- Ollama is installed and running (default: `http://localhost:11434`).
- Chroma index exists at `C:\MyWork\PMP\rag_langchain\chroma_db`.

## Tools exposed by MCP server

- `search_docs(query, top_k, db_dir?, collection?)`
  - Returns top matching chunks with metadata (`source`, `page`, `sheet`).
- `ask_docs(question, top_k, model?, base_url?, db_dir?, collection?)`
  - Retrieves top chunks, then answers with local Ollama model grounded in retrieved context.

## Default configuration

- Workspace root: `C:\MyWork\PMP`
- Collection: `pmp-docs`
- Ollama model: `qwen2.5:7b`
- Ollama base URL: `http://localhost:11434`

## Recommended usage

1. If user asks to find where content exists:
   - Call `search_docs` first.
2. If user asks for explanation/summary:
   - Call `ask_docs`.
3. If answer quality is low:
   - Increase `top_k` (e.g., 8-12) or switch model.

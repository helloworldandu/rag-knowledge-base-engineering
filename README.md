# RAG Knowledge Base Engineering

一个面向真实业务知识库场景的 RAG 工程化示例项目。项目目标不是堆框架，而是把文档入库、向量检索、Prompt 组装、答案生成、来源溯源、文档替换和检索评测做成一条可运行、可验证、可维护的闭环。

当前版本定位为 `v0.1`：基础能力完整，工程结构清楚，适合继续迭代 hybrid search、rerank、监控和更完整的自动化测试。

## Features

- Markdown / TXT 文本入库，PDF 入库
- md5 去重，避免重复写入向量库
- DashScope `text-embedding-v4` embedding
- Chroma 本地向量库持久化
- `metadata.source` 溯源，支持按 source 查询、删除和替换入库
- `top_k` / `max_score` 检索控制
- 外置 Prompt 模板
- FastAPI 服务：`/health`、`/ready`、`/upload_text`、`/upload_pdf`、`/ask`
- 统一请求日志，包含 request id、路径、状态码、耗时
- 脚本化入库、替换、删除、检索调试和检索评测
- 检索评测支持 JSON 报告输出
- Dockerfile / `.dockerignore`
- 基础测试和 `scripts/dev_check.py`

## Project Structure

```text
app/
  main.py                 # FastAPI application and request logging
  schemas.py              # Pydantic request/response models
  core/
    config.py             # environment variables and runtime checks
    logging_config.py     # logging format
  services/
    knowledge_base.py     # ingest, md5 dedupe, delete, PDF loading
    rag_query.py          # retrieval, context, prompt, answer generation
  chunking/
    splitters.py          # recursive / markdown_headers / faq_qa chunking

scripts/
  ingest_after_sales_docs.py
  replace_source.py
  eval_retrieval.py
  retrieval_debug.py
  inspect_source.py
  delete_source.py
  delete_ids.py
  dev_check.py

data/
  examples/               # source documents for demo knowledge base
  eval/                   # retrieval evaluation questions

prompts/
  rag_qa_zh.txt

storage/                  # local runtime files, not committed
reports/                  # generated evaluation reports, not committed
```

## Quick Start

### 1. Create environment

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API key

Copy `.env.example` to `.env`, then set your DashScope API key.

```env
DASHSCOPE_API_KEY=your_dashscope_api_key
```

### 3. Ingest example documents

```bash
python -m scripts.ingest_after_sales_docs
```

### 4. Start API

```bash
uvicorn app.main:app --reload
```

Health checks:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
```

Ask:

```bash
curl -X POST http://127.0.0.1:8000/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"手机激活了还能退吗？\",\"top_k\":5,\"max_score\":0.8}"
```

## Scripts

Batch ingest:

```bash
python -m scripts.ingest_after_sales_docs
```

Replace one source document:

```bash
python -m scripts.replace_source --filename faq.md
```

Inspect retrieval:

```bash
python -m scripts.retrieval_debug --query "手机激活了还能退吗？" --top-k 5
```

Inspect chunks by source:

```bash
python -m scripts.inspect_source --source faq.md
```

Evaluate retrieval and write report:

```bash
python -m scripts.eval_retrieval --report reports/retrieval_eval.json
```

Run local checks:

```bash
python -m scripts.dev_check
```

## Docker

```bash
docker build -t rag-kb-engineering .
docker run --env-file .env -p 8000:8000 rag-kb-engineering
```

## API Notes

`/health` only checks whether the web process is alive.

`/ready` checks whether runtime prerequisites exist:

- prompt file exists
- storage parent directory exists
- DashScope API key is configured

This separation is intentional. A process can be alive while not ready to serve RAG traffic.

## Design Notes

更多重构记录和踩坑说明见：[docs/engineering-notes.md](docs/engineering-notes.md)。

### Why keep metadata.source

RAG answers must be traceable. During ingest, each chunk gets a `source` value. This enables:

- returning sources with answers
- debugging retrieval by source
- deleting or replacing all chunks from one document

### Why keep prompt outside code

Prompt is part of product behavior. Keeping it in `prompts/rag_qa_zh.txt` allows prompt iteration without changing retrieval code.

### Why evaluation is script-based

This project uses a lightweight retrieval evaluation script instead of a heavy evaluation framework. The script checks source hits and keyword hits, then writes a JSON report. This is enough for early-stage iteration and leaves room for later metrics such as top1 hit rate, MRR, rerank comparison and regression reports.

### Why not over-abstract

The project keeps four clear boundaries:

- API layer: request/response and HTTP errors
- Service layer: ingest and query workflows
- Chunking layer: document splitting strategies
- Scripts: operational and debugging tasks

This is easier to explain and maintain than adding abstract base classes before the project needs them.

## Tests

```bash
pytest
```

Current tests cover:

- Markdown / FAQ / recursive chunking
- FastAPI health check when FastAPI is installed

## Roadmap

- Add mock embedding and mock LLM tests
- Add API tests for upload and ask workflows
- Add hybrid retrieval: BM25 + vector search
- Add rerank stage after vector recall
- Add Markdown evaluation summary beside JSON report
- Add GitHub Actions CI
- Add benchmark notes for chunk strategy comparison

# RAG Knowledge Base Engineering

## 一个从 0 到 1 整理出来的 RAG 知识库工程项目

[![Python](https://img.shields.io/badge/Python-3.12-blue)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-service-009688)](#)
[![Vector DB](https://img.shields.io/badge/VectorDB-Chroma-6f42c1)](#)
[![RAG](https://img.shields.io/badge/RAG-evaluable-orange)](#)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ed)](#)

> 这个仓库不是那种只有几行调用代码的 RAG Demo。我更想把一个 RAG 项目里真正绕不开的东西拆开讲清楚：文档怎么入库，chunk 怎么切，向量怎么查，Prompt 怎么拼，答案怎么带来源，文档更新了怎么替换，效果怎么评测。

这个项目的定位比较明确：它不是追求大而全的企业系统，而是一个适合学习和展示的 RAG 知识库工程样板。代码尽量保持直接，不为了“显得高级”去加复杂抽象，但会保留真实项目里该有的入库、检索、溯源、替换、评测、日志和部署准备。

当前是 `v0.1`。第一版先把基础闭环做稳，后面再逐步加 hybrid search、rerank、更多测试和评测报告。这样 GitHub 上也能留下一个比较自然的迭代过程。

## 为什么做这个项目

很多 RAG 教程到“把文档塞进向量库，然后问一个问题”就结束了。但真到自己整理项目时，会发现还有一堆细节：

- 同一个文档重复入库怎么办？
- 回答里的来源怎么返回？
- 政策文档更新了，旧 chunks 怎么删？
- 检索结果到底好不好，靠感觉还是靠评测？
- FastAPI 接口、日志、配置、Docker、CI 要不要补？

这个项目就是围绕这些问题一点点整理出来的。它适合作为学习 RAG 的起点，也适合作为后续继续扩展的基础仓库。

## 搜索关键词

RAG、检索增强生成、知识库问答、大模型应用开发、AI 应用工程、向量数据库、Chroma、FastAPI、LangChain、DashScope、Qwen、文档入库、来源溯源、检索评测、RAG 教程、RAG Demo、RAG 工程化。

## 适合谁看

- 正在学 RAG、LLM 应用开发、AI 应用工程的人。
- 已经会调大模型 API，但不知道怎么把它整理成一个项目的人。
- 想做 GitHub 展示项目，需要一个能跑、能讲、还能继续迭代的 RAG 样板的人。
- 想搞清楚入库、切分、检索、Prompt、溯源、评测分别在干什么的人。

## 看完大概能学到什么

- 为什么 RAG 不能只看“回答出来了没有”，还要看检索命中和来源。
- 为什么每个 chunk 都要保留 `metadata.source`。
- 为什么知识库要支持按 source 删除和替换。
- 为什么 Prompt 不应该直接写死在业务代码里。
- 为什么要区分 `/health` 和 `/ready`。
- 为什么要有检索评测脚本，而不是靠手动问几个问题判断效果。
- 一个 RAG 项目从学习 Demo 往工程项目走，至少要补哪些东西。

## 3 分钟看懂项目

如果你刚点进来，不想一上来就翻所有代码，可以先看这几处：

- [app/services/knowledge_base.py](app/services/knowledge_base.py)：文档入库、md5 去重、source 级删除和替换能力。
- [app/services/rag_query.py](app/services/rag_query.py)：检索、score 过滤、context 构造、Prompt 调用和 sources 返回。
- [scripts/eval_retrieval.py](scripts/eval_retrieval.py)：不是只看单次回答，而是用评测集检查检索命中并输出 JSON 报告。
- [app/main.py](app/main.py)：FastAPI 接口、请求日志、`/health` 和 `/ready` 分离。
- [docs/engineering-notes.md](docs/engineering-notes.md)：记录编码、运行态文件、依赖和测试分层等真实工程问题。
- [docs/showcase.md](docs/showcase.md)：项目亮点、可讲设计和后续迭代计划。
- [docs/learning-path.md](docs/learning-path.md)：按阶段学习这个项目的路线。
- [docs/github-discovery.md](docs/github-discovery.md)：GitHub 发布、标签和曝光策略。

## RAG 流程图

```mermaid
flowchart LR
    A["Markdown / TXT / PDF"] --> B["Chunking Strategy"]
    B --> C["DashScope Embedding"]
    C --> D["Chroma Vector Store"]
    D --> E["Top-K Retrieval + Score Filter"]
    E --> F["Context Builder"]
    F --> G["Prompt Template"]
    G --> H["Qwen Answer"]
    H --> I["Answer + Sources"]

    J["replace_source.py"] --> D
    K["eval_retrieval.py"] --> E
```

## 项目能力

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
- GitHub Actions CI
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
- Add benchmark notes for chunk strategy comparison

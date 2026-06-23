# RAG Knowledge Base Engineering

一个面向面试展示的 RAG 知识库问答项目，重点不是堆复杂框架，而是把“文档入库、向量检索、Prompt 组装、答案生成、来源溯源、文档替换、检索评测”做成清楚可运行的工程闭环。

## 项目能力

- 支持 Markdown / TXT 文本入库，支持 PDF 入库
- 基于 md5 做重复内容跳过
- DashScope `text-embedding-v4` 生成 embedding
- Chroma 本地向量库持久化
- 每个 chunk 保留 `metadata.source`，支持来源追踪、按 source 查询、删除和替换
- 支持 `top_k` 和 `max_score` 控制检索结果
- 外置 Prompt 模板，便于调整 RAG 回答策略
- FastAPI 提供 `/health`、`/upload_text`、`/upload_pdf`、`/ask`
- 提供批量入库、替换文档、检索调试、检索评测脚本
- 提供基础测试，保证 chunk 策略和 API 健康检查可运行

## 目录结构

```text
app/
  main.py                 # FastAPI 入口，只保留 RAG API
  schemas.py              # 请求和响应模型
  core/
    config.py             # 环境变量和路径配置
    logging_config.py     # 统一日志格式
  services/
    knowledge_base.py     # 入库、去重、删除、PDF 处理
    rag_query.py          # 检索、context、prompt、生成答案
  chunking/
    splitters.py          # recursive / markdown_headers / faq_qa 三种切分策略

scripts/
  ingest_after_sales_docs.py  # 批量入库示例知识库
  replace_source.py           # 按 source 删除并重新入库
  eval_retrieval.py           # 检索评测
  retrieval_debug.py          # 查看某个问题的 raw retrieval
  inspect_source.py           # 查看某个 source 的 chunk
  delete_source.py            # 按 source 删除
  delete_ids.py               # 按 Chroma ids 删除

data/
  examples/               # 示例知识库原始文档
  eval/                   # 检索评测数据

prompts/
  rag_qa_zh.txt           # RAG 问答 Prompt

storage/                  # 本地运行态数据，Chroma 和 md5 文件不提交
```

## 快速开始

### 1. 创建环境

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置密钥

复制 `.env.example` 为 `.env`，填入 DashScope API Key。

```env
DASHSCOPE_API_KEY=your_dashscope_api_key
```

### 3. 批量入库示例文档

```bash
python -m scripts.ingest_after_sales_docs
```

### 4. 启动 API

```bash
uvicorn app.main:app --reload
```

访问：

- `GET http://127.0.0.1:8000/health`
- `POST http://127.0.0.1:8000/ask`

请求示例：

```json
{
  "query": "手机激活了还能退吗？",
  "top_k": 5,
  "max_score": 0.8
}
```

## 常用脚本

批量入库：

```bash
python -m scripts.ingest_after_sales_docs
```

替换某个文档：

```bash
python -m scripts.replace_source --filename faq.md
```

调试检索结果：

```bash
python -m scripts.retrieval_debug --query "手机激活了还能退吗？" --top-k 5
```

查看某个来源的 chunks：

```bash
python -m scripts.inspect_source --source faq.md
```

运行检索评测：

```bash
python -m scripts.eval_retrieval
```

## 设计说明

### 为什么保留 source

RAG 项目不能只返回答案，还要能说明答案来自哪里。本项目在入库时把文件名写入 `metadata.source`，所以可以做到：

- 回答时返回 sources
- 调试时查看命中的文件和 chunk
- 文档更新时按 source 删除旧 chunks，再重新入库

### 为什么 Prompt 外置

Prompt 是 RAG 效果的一部分，但不应该和检索代码混在一起。放到 `prompts/rag_qa_zh.txt` 后，可以单独调回答风格和约束，不影响服务代码。

### 为什么提供评测脚本

只看一次回答是否正确不够稳定。`scripts/eval_retrieval.py` 用问题集检查 top3 是否命中预期来源、内容是否包含关键字，用来快速发现 chunk 策略或检索参数变化带来的退化。

### 为什么没有引入复杂框架

这个项目的目标是面试可讲、代码能跑、结构清楚。当前阶段只保留必要分层：

- API 层：请求校验和响应
- Service 层：入库和查询业务逻辑
- Chunking 层：切分策略
- Scripts：运维和调试动作

这比把项目一开始拆成很多抽象类更容易理解和维护。

## 运行测试

```bash
pytest
```

当前测试覆盖：

- Markdown / FAQ / recursive chunk 策略
- FastAPI `/health` 基础检查

## GitHub 提交建议

不要提交以下运行态内容：

- `.env`
- `storage/chroma_db/`
- `storage/ingested_md5.txt`
- `__pycache__/`
- `.pytest_cache/`


# Project Walkthrough

这份文档记录我建议的读代码顺序。项目文件不算多，但如果一上来从入口一路跳到 LangChain 和 Chroma，容易把主线看散。

## 1. 先看 API 入口

文件：

- `app/main.py`
- `app/schemas.py`

先确认项目对外暴露了哪些接口：

- `/health`：进程健康检查
- `/ready`：运行前置条件检查
- `/upload_text`：文本入库
- `/upload_pdf`：PDF 入库
- `/ask`：RAG 问答

这里主要看请求模型、响应模型、错误处理和请求日志，不需要一开始就钻到向量库细节里。

## 2. 再看文档入库

文件：

- `app/services/knowledge_base.py`
- `app/chunking/splitters.py`
- `scripts/ingest_after_sales_docs.py`

这一部分是知识库的写入流程：

1. 读取原始文档。
2. 根据文件类型和内容选择 chunk 策略。
3. 给每个 chunk 加上 `source`、`chunk_type` 等 metadata。
4. 调 embedding。
5. 写入 Chroma。
6. 记录 md5，避免重复入库。

我把 Markdown、FAQ 和普通文本分成不同策略，是因为售后政策类文档通常天然有标题结构，直接按固定长度切不一定合适。

## 3. 然后看问答链路

文件：

- `app/services/rag_query.py`
- `prompts/rag_qa_zh.txt`

一次问答大概是：

1. 用户传入 query。
2. Chroma 做相似度检索。
3. 根据 `max_score` 过滤低相关结果。
4. 把命中的 chunks 拼成 context。
5. 套入 Prompt 模板。
6. 调用 Qwen 生成答案。
7. 返回 answer 和 sources。

这里最值得注意的是 sources。RAG 项目不能只返回答案，还要能说明答案大概来自哪些文档。

## 4. 看文档更新流程

文件：

- `scripts/replace_source.py`
- `scripts/delete_source.py`
- `scripts/inspect_source.py`

真实知识库不是一次性导入。文档会改，旧内容要能删掉。这里用 `metadata.source` 做最小粒度的文档替换：

1. 查 source 对应的 chunks。
2. 删除这些 chunks。
3. 重新读取原文档。
4. 跳过 md5 检查重新入库。
5. 再确认新 chunks 数量。

这个能力比单纯“上传文档”更接近实际维护场景。

## 5. 最后看评测脚本

文件：

- `data/eval/eval_questions.json`
- `scripts/eval_retrieval.py`

评测脚本目前不复杂，主要检查：

- top3 是否命中预期 source
- 命中文档是否包含预期关键词
- 是否输出 JSON report

这不是完整的 RAG 评测体系，但比只手动问几个问题可靠。后续如果加 hybrid search 或 rerank，也可以用这份评测数据做前后对比。

## 6. 工程化部分

文件：

- `app/core/config.py`
- `app/core/logging_config.py`
- `Dockerfile`
- `.github/workflows/ci.yml`
- `scripts/dev_check.py`

这些文件不是 RAG 算法本身，但会影响项目是否像一个能维护的服务：

- 配置从 `.env` 读，不把密钥写进代码。
- `/ready` 提前发现 Prompt、storage、API key 是否缺失。
- 请求日志记录 request id 和耗时。
- `dev_check.py` 本地跑语法检查和测试。
- CI 在 GitHub 上自动跑检查。


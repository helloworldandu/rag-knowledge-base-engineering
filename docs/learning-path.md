# Learning Path

这份文档给正在学习 RAG 的同学使用。建议不要一上来就看所有代码，而是按阶段理解。

## Stage 1：先跑起来

目标：知道这个项目怎么启动，接口怎么调用。

建议阅读：

- `README.md`
- `app/main.py`
- `.env.example`

需要理解：

- FastAPI 如何暴露 `/health`、`/ready`、`/ask`
- `.env` 为什么不能提交到 Git
- `/health` 和 `/ready` 有什么区别

## Stage 2：理解文档怎么进入知识库

目标：理解“入库”不是简单保存文本，而是切分、加 metadata、写入向量库。

建议阅读：

- `app/services/knowledge_base.py`
- `app/chunking/splitters.py`
- `scripts/ingest_after_sales_docs.py`

需要理解：

- md5 去重解决什么问题
- chunk_size 和 chunk_overlap 是什么
- 为什么 Markdown 和 FAQ 需要不同切分策略
- `metadata.source` 为什么重要

## Stage 3：理解一次 RAG 问答怎么发生

目标：理解从用户问题到最终答案的完整路径。

建议阅读：

- `app/services/rag_query.py`
- `prompts/rag_qa_zh.txt`
- `app/schemas.py`

需要理解：

- `top_k` 控制召回数量
- `max_score` 过滤低相关结果
- context 是怎么拼出来的
- Prompt 为什么外置
- sources 为什么要和 answer 一起返回

## Stage 4：理解文档更新和替换

目标：理解真实知识库不是一次性导入，而是会不断更新。

建议阅读：

- `scripts/replace_source.py`
- `scripts/delete_source.py`
- `scripts/inspect_source.py`

需要理解：

- 为什么要按 source 删除
- 替换入库为什么要跳过 md5 检查
- 如何检查某个文档实际生成了哪些 chunks

## Stage 5：理解检索评测

目标：不要只靠“问一个问题感觉还行”判断 RAG 效果。

建议阅读：

- `data/eval/eval_questions.json`
- `scripts/eval_retrieval.py`
- `reports/.gitkeep`

需要理解：

- expected_sources 是什么
- expected_keywords 是什么
- 为什么要输出 JSON report
- 改 chunk 策略后如何观察效果有没有退化

## Stage 6：理解工程化补强

目标：理解项目为什么看起来不像散装 Demo。

建议阅读：

- `Dockerfile`
- `.github/workflows/ci.yml`
- `scripts/dev_check.py`
- `docs/engineering-notes.md`

需要理解：

- Docker 解决运行环境问题
- CI 解决每次提交自动检查问题
- dev_check 解决本地提交前自检问题
- engineering notes 记录项目维护中的真实坑

## 推荐学习顺序

1. 先跑通 README 的 Quick Start。
2. 用 `scripts.ingest_after_sales_docs` 入库。
3. 用 `/ask` 问一个售后政策问题。
4. 用 `scripts.retrieval_debug` 看命中的 chunk。
5. 用 `scripts.inspect_source` 看某个文档的 chunks。
6. 修改一份 Markdown 文档，用 `scripts.replace_source` 替换入库。
7. 跑 `scripts.eval_retrieval` 生成评测报告。
8. 最后再看 Docker、CI 和工程笔记。


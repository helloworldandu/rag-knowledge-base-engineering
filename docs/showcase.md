# Project Showcase

这份文档用于帮助 reviewer 快速理解项目亮点。README 负责运行说明，这里负责说明“为什么这个项目比普通 RAG Demo 更值得点开看”。

## One-Line Pitch

一个可评测、可替换、可溯源的 RAG 知识库工程样板，而不是只把 LangChain 示例代码接到 FastAPI 上。

## What Makes It Different

### 1. Source-level document operations

普通 Demo 往往只做“上传后能问答”。这个项目保留 `metadata.source`，所以能做到：

- 回答时返回来源
- 调试时查看某个 source 的 chunks
- 文档更新时按 source 删除旧 chunks
- 删除后重新入库，形成可维护的更新流程

这接近真实知识库系统要面对的问题：文档不是一次性导入，而是会不断更新。

### 2. Retrieval evaluation as a first-class workflow

项目包含 `data/eval/eval_questions.json` 和 `scripts/eval_retrieval.py`，用于检查：

- top3 是否命中预期来源
- 命中文档内容是否包含关键字段
- 输出 JSON report，方便后续做回归对比

这比“我试了一个问题能回答”更可信。

### 3. Operational readiness

服务提供两个检查接口：

- `/health`：进程是否活着
- `/ready`：Prompt、storage、API Key 是否满足 RAG 请求条件

同时请求日志会记录 request id、path、status code 和耗时，便于定位问题。

### 4. Engineering notes

`docs/engineering-notes.md` 记录了项目中真实遇到的问题：

- Windows 终端中文乱码
- Chroma 和 md5 运行态文件为什么不提交
- health 和 ready 为什么分开
- 为什么测试要先覆盖确定性逻辑

这让项目更像一个持续维护的工程，而不是一次性作业。

## Interview Talking Points

可以重点讲这几条：

- RAG 项目不能只关注生成答案，检索质量和来源溯源同样重要。
- source metadata 是文档更新、调试和可解释性的基础。
- `max_score` 提供了简单但有效的低相关结果过滤能力。
- Prompt 外置让回答策略可以独立迭代。
- 评测脚本让 chunk 策略和检索参数变化可以被观察，而不是靠感觉判断。
- `/health` 和 `/ready` 分离体现了服务部署时的基本工程意识。

## Why v0.1 Is Intentionally Small

第一版没有直接加入 GraphRAG、Agent 或复杂工作流，因为这些能力会改变项目主线。当前版本先把基础 RAG 工程闭环做好。

后续迭代可以按优先级加入：

1. mock embedding / mock LLM 测试
2. hybrid search：BM25 + vector search
3. rerank stage
4. Markdown evaluation summary
5. 更多 chunk strategy 对比实验

这样的演进路径比一次性堆很多 buzzword 更可信。

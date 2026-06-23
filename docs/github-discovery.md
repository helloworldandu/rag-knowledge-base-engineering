# GitHub Discovery Strategy

GitHub 搜索排序不是完全可控的。新仓库刚发布时没有 star、fork、外链和历史活跃度，通常不会马上排在前面。这个文档记录项目发布时可以做的基础优化，让项目更容易被搜到、点开和收藏。

## 1. Repository Name

当前仓库名：

```text
rag-knowledge-base-engineering
```

保留这个名字的原因：

- 包含 `rag`
- 包含 `knowledge-base`
- 包含 `engineering`
- 比 `rag-demo` 更像工程项目

如果后续想更偏中文学习者，也可以在 README 标题里强调：

```text
一个从 0 到 1 的 RAG 知识库工程化项目
```

不要把仓库名改成太长的中文拼音，GitHub 搜索和传播都不方便。

## 2. Repository Description

建议 GitHub About 描述填写：

```text
一个面向中文学习者的 RAG 知识库工程化项目：FastAPI + Chroma + DashScope，包含文档入库、来源溯源、替换入库、检索评测、Docker 和 CI。
```

这个描述同时覆盖：

- 目标人群：中文学习者
- 技术栈：FastAPI / Chroma / DashScope
- 项目能力：入库、溯源、替换、评测、Docker、CI

## 3. GitHub Topics

建议设置这些 topics：

```text
rag
retrieval-augmented-generation
llm
llm-app
ai-application
knowledge-base
vector-database
fastapi
chroma
langchain
dashscope
qwen
rag-evaluation
rag-tutorial
chinese-rag
ai-engineering
```

说明：

- `rag`、`retrieval-augmented-generation`：覆盖英文搜索。
- `rag-tutorial`、`chinese-rag`：面向中文学习人群。
- `fastapi`、`chroma`、`langchain`、`dashscope`、`qwen`：覆盖技术栈搜索。
- `rag-evaluation`：突出这个项目不是只做问答 Demo。

## 4. README First Screen

GitHub 用户是否继续看，基本取决于 README 第一屏。

当前第一屏已经包含：

- 中文标题：一个从 0 到 1 的 RAG 知识库工程化项目
- badges：Python / FastAPI / Chroma / RAG / Docker
- 一句话定位：不是一段 LangChain 调用代码，而是一套完整工程练习
- 搜索关键词
- 适合人群
- 3 分钟看懂项目

这些内容的目标是让学习者快速判断：

```text
这个项目能不能帮我学会 RAG？
这个项目是不是比普通 Demo 更完整？
我能不能跟着跑起来？
```

## 5. Release and Activity

上传 GitHub 后建议打第一个 release：

```text
v0.1.0 - RAG knowledge base engineering baseline
```

Release 内容可以写：

- FastAPI RAG service
- Chroma vector store
- Markdown / PDF ingest
- source-level replace
- retrieval evaluation
- Dockerfile
- GitHub Actions CI
- learning path and engineering notes

后续每 1-2 周做一次真实迭代，比一次性堆完更自然：

- `v0.2.0`：mock embedding / mock LLM tests
- `v0.3.0`：hybrid search
- `v0.4.0`：rerank
- `v0.5.0`：evaluation report markdown summary

## 6. External Traffic

GitHub 搜索之外，外部入口也很重要。

可以发布学习记录到：

- 掘金
- CSDN
- 知乎
- B 站动态或视频
- 小红书技术笔记
- 个人博客

标题不要写得太空，建议类似：

```text
我把一个 RAG Demo 重构成了可评测的知识库工程项目
从 0 到 1 做一个能讲清楚的 RAG 知识库项目
RAG 不只是调用 LangChain：入库、溯源、替换和评测怎么做
```

这些外部链接会带来点击，也会让项目看起来更像持续维护的学习工程。

## 7. What Not To Do

不要做这些：

- 不要堆无关 buzzword。
- 不要把没有实现的能力写进 Features。
- 不要为了搜索写一大段重复关键词。
- 不要买 star 或刷 star。
- 不要把项目说成完整生产级系统。

更稳的表达是：

```text
这是一个面向学习和展示的 RAG 工程化项目，已经具备入库、检索、溯源、替换、评测、日志、Docker 和 CI，后续会继续迭代 hybrid search 和 rerank。
```


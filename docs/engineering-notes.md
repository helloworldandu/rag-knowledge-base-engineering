# Engineering Notes

这份文档记录项目整理过程中实际遇到过的问题和处理方式。不是设计文档，也不是教程，只保留一些后面可能还会踩到的点。

## 2026-06-23：PowerShell 显示中文乱码

整理 README、Prompt 和示例数据时，PowerShell 里 `Get-Content` 显示过乱码。第一反应是担心文件内容已经损坏。

后来用 Python 按 UTF-8 读取并转成 Unicode escape 检查：

```bash
python -c "from pathlib import Path; print(Path('README.md').read_text(encoding='utf-8')[:80].encode('unicode_escape').decode())"
```

输出是 `\u4e00\u4e2a...` 这类内容，说明文件本身还是 UTF-8，问题主要在终端显示。

处理：

- 文件读写统一显式使用 `encoding="utf-8"`。
- `.gitattributes` 设置 `* text=auto eol=lf`，减少换行差异。
- `config.py` 里中文分隔符改成 Unicode escape，例如 `"\u3002"`。

## 2026-06-23：不要把 Chroma 和 md5 运行态提交进仓库

原项目里有 `chroma_db/`、`md5.text`、一些中间 JSON 文件。拆新仓库时没有直接带过去。

原因：

- Chroma 数据和本地 embedding 模型、依赖版本、入库顺序有关，不适合作为源码提交。
- md5 文件只是本地入库历史，换一台机器后应该重新生成。
- 评测报告也应该能通过脚本重新生成。

现在 `.gitignore` 里忽略：

```text
storage/chroma_db/
storage/*.txt
reports/*.json
reports/*.md
```

目录本身用 `.gitkeep` 保留。

## 2026-06-23：health 不等于 ready

一开始只有 `/health`，返回 `{"status": "ok"}`。这个只能说明 FastAPI 进程活着，不能说明 RAG 请求一定可用。

后来加了 `/ready`，检查：

- Prompt 文件是否存在
- storage 父目录是否存在
- DashScope API Key 是否配置

这样本地启动或部署时，可以更早发现配置问题。

## 2026-06-23：API Key 缺失时要尽早报错

最初服务会在创建 embedding 或调用 LLM 时才暴露 API Key 问题。这个错误离真正原因太远。

现在通过 `require_dashscope_api_key()` 提前检查。如果没有配置，会直接提示复制 `.env.example` 到 `.env` 并设置 key。

同时 `/ready` 也会把 `dashscope_api_key_configured` 标出来。

## 2026-06-23：eval 脚本从只打印改成可保存报告

最早的评测脚本只在终端打印每个 case 的命中情况。这样能看，但不方便保留结果，也不方便后续对比。

现在 `scripts/eval_retrieval.py` 支持：

```bash
python -m scripts.eval_retrieval --report reports/retrieval_eval.json
```

报告文件不提交，但可以本地保留，用来比较 chunk 策略或检索参数调整前后的效果。

## 2026-06-23：测试先覆盖稳定逻辑

完整 RAG 链路依赖 DashScope、Chroma 和本地数据，直接写成单元测试会比较重，也容易受外部环境影响。

第一版测试先覆盖这些更稳定的部分：

- chunk 策略
- 配置检查
- `/health` smoke test

后续再补 API workflow 测试。

## 2026-06-23：文档表达做过一次收敛

README 曾经加过偏“项目推广”的内容，比如搜索关键词、面向人群、曝光策略等。后来觉得这些东西放在公开仓库里不太自然，容易显得像为了流量包装。

现在 README 只保留：

- 项目背景
- 核心能力
- 读代码入口
- Quick Start
- 设计取舍
- Roadmap

GitHub 曝光策略这类内容不再放进公开仓库。

## 2026-06-23：修掉 delete_by_ids 的复制错误

`KnowledgeBaseService.delete_by_ids()` 里有一行日志是从 `delete_by_source()` 复制过来的：

```python
logger.info("chunks deleted by source, source=%s, count=%s", source, len(ids))
```

但 `delete_by_ids()` 作用域里没有 `source` 变量，真正执行删除时会报 `NameError`。

处理：

- `delete_by_ids()` 的日志改成只记录删除数量。
- `delete_by_source()` 里保留 source 维度日志。
- 新增一个轻量 AST 测试，检查 `delete_by_ids()` 里不要再引用 `source`。

这个问题也提醒了一点：日志代码也需要测试或静态检查，不能因为它“不影响主流程”就忽略。

## 2026-06-29：给 RAG query 补 mock 测试

这次对应 GitHub issue #1：`Add mock embedding and mock LLM tests`。

原来的 `KnowledgeQueryService` 在构造时会直接初始化 Chroma、DashScope embedding 和 OpenAI client。本地单元测试如果直接 import 并实例化它，就容易变成外部服务集成测试。

处理：

- `KnowledgeQueryService` 支持传入 `chroma` 和 `llm_client`。
- 真实运行时不传参数，仍然按原来的方式初始化 Chroma 和 LLM client。
- 测试时传入 `FakeChroma` 和 `FakeLLMClient`，不需要 DashScope API key，也不需要本地 Chroma runtime。
- 真实依赖改成懒加载，避免 mock 测试 import 文件时就要求安装 LangChain / OpenAI。

测试覆盖：

- 有检索结果时，可以生成 answer、context、prompt 和 sources。
- `max_score` 过滤掉所有结果时，返回“根据已知资料无法回答。”。
- 空 query 不触发检索，直接返回空结果。

这次测试还顺手暴露了一个配置路径问题：`PROJECT_ROOT` 之前多取了一层父目录，导致 prompt 路径指到了仓库外面。已改成项目根目录，并加了配置测试锁住这个行为。

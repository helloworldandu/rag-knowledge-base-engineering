# Engineering Notes

这份文档记录项目重构和工程化过程中遇到的问题。它不是使用说明，而是为了保留真实的技术决策和踩坑过程，方便后续复盘。

## 1. Windows 终端中文乱码

现象：

- Markdown、Prompt、示例数据本身是 UTF-8。
- 但在 PowerShell 里用 `Get-Content` 查看时，中文可能显示成乱码。

判断方式：

```bash
python -c "from pathlib import Path; print(Path('README.md').read_text(encoding='utf-8')[:80].encode('unicode_escape').decode())"
```

如果输出是 `\u4e00\u4e2a...` 这类 Unicode escape，说明文件内容本身没有损坏，只是终端显示编码问题。

处理：

- 文本文件统一按 UTF-8 读取和写入。
- `.gitattributes` 设置文本文件使用 LF，减少跨平台换行差异。
- 代码里少量中文分隔符改成 Unicode escape，例如 `"\u3002"` 表示中文句号。

## 2. 不提交向量库和运行态文件

Chroma 数据库、md5 记录、评测报告属于运行态数据，不应该直接提交到 Git。

原因：

- Chroma 数据会随本机环境、依赖版本、embedding 模型变化。
- md5 文件是本地入库历史，不代表项目源码。
- 评测报告应该可重新生成，不应该和源码强绑定。

当前处理：

```text
storage/chroma_db/
storage/*.txt
reports/*.json
reports/*.md
```

这些路径在 `.gitignore` 中忽略，只保留 `.gitkeep` 维持目录结构。

## 3. health 和 ready 分开

`/health` 只检查服务进程是否活着。

`/ready` 检查运行 RAG 所需条件：

- Prompt 文件存在
- storage 父目录存在
- DashScope API Key 已配置

这样做的原因是：服务进程能启动，不代表它已经可以处理真实 RAG 请求。生产系统里这两个概念通常要分开。

## 4. API Key 缺失要明确失败

一开始如果 API Key 缺失，可能要等到 embedding 或 LLM 请求时才报错，定位不够直接。

现在的处理：

- `require_dashscope_api_key()` 在创建 RAG 服务时明确检查。
- 缺失时抛出清晰错误：提示复制 `.env.example` 到 `.env` 并配置 key。
- `/ready` 可以提前发现配置不完整。

## 5. 为什么 requirements 使用版本范围

裸依赖容易出现“今天能跑，过几个月新版本装不上或行为变了”的问题。

当前采用范围约束：

```text
fastapi>=0.115,<1.0
langchain>=0.2,<0.4
chromadb>=0.5,<1.0
```

这不是完全锁死版本，但能避免大版本升级带来的破坏。后续如果要更严格，可以增加 `requirements.lock.txt` 或切到 `uv` / `poetry`。

## 6. 测试分层

当前测试故意先覆盖低成本、高确定性的部分：

- chunk 策略
- 配置检查
- FastAPI health smoke test

RAG 完整链路依赖外部 embedding、LLM 和本地向量库，更适合作为 integration test 或脚本验证，而不是一开始全部塞进单元测试。

后续计划：

- 增加 mock embedding
- 增加 mock LLM
- 测试 `/upload_text` 和 `/ask` 的主要流程
- 把检索评测报告纳入定期回归

## 7. 为什么第一版不加入太多前沿能力

这个项目当前定位是 RAG 基础工程项目。第一版优先保证：

- 能跑
- 能验证
- 能解释
- 能维护

hybrid search、rerank、GraphRAG、Agent workflow 这些能力可以逐步加入。如果第一版一次塞太多，反而会让项目主线变乱，也不利于面试时讲清楚每个设计。


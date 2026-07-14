# loop_engineering_lab

A small, **runnable** reference implementation that accompanies *Loop
Engineering: A Practitioner's Guide*. Each module maps to a chapter so you can
read the book and the source side by side.

It runs with **no API key** by default — the LLM is a deterministic mock, so
the demos and tests are reproducible offline and in CI.


📚 相关书籍与资料
《Loop Engineering: A Practitioner's Guide》配套代码仓库
这是一个与书名完全对应的GitHub仓库，提供了书中各章节的可运行示例代码，是学习该书的重要实践资源。
官方配套代码仓库是：
仓库地址：https://github.com/lamhotsiagian/loop-engineering
仓库说明：这是一个小型的、可直接运行的参考实现。每个代码模块都对应书中的一个章节，方便你对照学习。仓库使用Python编写，其设计亮点在于默认无需API Key即可运行，因为内置了一个确定性的模拟LLM，保证了示例的可复现性。
书籍下载地址
关于这本书的电子版，目前没有找到官方提供的免费下载渠道。

《Loop Engineering: How to Stop Prompting Agents and Start Designing the Systems That Do It for You》
亚马逊在售的电子书，属于“The AI Practitioner Library”系列。副标题点明了核心思想：从“提示”AI转向“设计”让AI自动运行的系统。

《Loop Engineering: The Practical Guide to Building AI Agents That Work While You Sleep.》
Leanpub平台在售的电子书。强调构建能在你睡觉时工作的AI代理系统，被描述为第一本关于此主题的综合性实用指南。

《Loop Engineering: Scaling and Governing Agentic AI》
亚马逊在售，作者为Sho Shimoda。这本书侧重于规模化与治理，探讨如何将脆弱的实验性循环构建为安全、可治理的系统。

《Loop Engineering》橙皮书 (Orange Book)
一份由“HuaShu”编写的中文资料，旨在用通俗语言解释“循环工程”概念，并提供中英文PDF下载。
书名：《Loop Engineering: Stop Asking Me What It Is》（橙皮书系列）

💡 补充说明
“循环工程”是一个新兴领域：搜索结果也显示，大量文章、博客和指南在讨论“Loop Engineering”。这表明“循环工程”是2026年AI领域的一个热门概念，相关的出版物和实践指南正在涌现。
概念核心：这些书籍和文章的核心思想是相通的，即设计一个能够自主运行、迭代、验证并完成任务的AI系统（循环），而不是手动进行单次提示。
cobusgreyling/loop-engineering：一个提供实用模式、启动工具包和CLI工具的项目，旨在帮助你设计能自动提示和编排AI Agent的系统。
ChaoYue0307/awesome-loop-engineering：一个精心策划的“循环工程”资源列表，包含模式、示例和参考链接。





## Layout

| Path | Chapter | Purpose |
|------|---------|---------|
| `llm/base.py` | 2 | `LLMClient` protocol, `Message`, `LLMResponse` |
| `llm/mock.py` | 2 | Deterministic, scripted mock model |
| `llm/openai_adapter.py` | 2 | Optional real provider (no hard dependency) |
| `core/state.py` | 2 | Loop state machine (`LoopPhase`, `LoopState`) |
| `core/control.py` | 3 | `Budget`, `TerminationPolicy`, stopping rules |
| `core/agent_loop.py` | 2 | The observe–reason–act loop |
| `tools/` | 6 | Tool registry + sandboxed built-ins |
| `memory/` | 4 | Working + episodic memory |
| `verifiers/` | 8 | Verdict-returning verifiers |
| `observability/` | 13 | Structured tracer |
| `tests/` | — | Hermetic unit tests |

## Run
```bash
直接运行:python __main__.py demo 或 python __main__.py budget
也可从父目录 D:\Github_romote 用包方式运行
# from the repository root
python -m loop_engineering_lab demo      # a verified ReAct loop, end to end
python -m loop_engineering_lab budget     # a runaway loop stopped by its budget

# tests
pip install pytest
pytest loop_engineering_lab/tests  ##===================================loop_engineering_lab
```


## Use a real model (optional)
```bash
pip install openai
export OPENAI_API_KEY=sk-...
python -m loop_engineering_lab demo --real
```
The agent loop depends only on the `LLMClient` protocol, so swapping the mock
for a real provider changes no orchestration code — that seam is the point.
# loop-engineering


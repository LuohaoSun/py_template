# 项目说明

本文件只放全局常设规则；重复流程与专题规范分开维护：

- 仓库级流程 → `.agents/skills/`（按需加载）
- 决策记录 → `.agents/notes/`（规则与模板见其 `README.md`）
- 文档协议 → `docs/AGENTS.md`

## 项目结构

- `src/`：源码目录。
- `tests/`：测试；`tests/architecture/` 放全局不变量检查（如决策记录格式）。
- `docs/`：项目文档，按信息来源分层，协议见 `docs/AGENTS.md`。
- `.agents/`：`skills/` 放仓库级流程，`notes/` 放决策记录。
- `pyproject.toml`：项目配置与依赖（uv/hatch 管理）。

## 工具链

- 使用 `uv` 管理依赖；运行脚本用 `uv run ...`，而非 `python ...`。
- 安装依赖用 `uv sync --all-extras`；日常开发可用 `uv sync --group dev`。
- 使用 Ruff 格式化与 lint：`uv run ruff check . --fix`、`uv run ruff format .`；类型检查用 `uv run pyright`。
- Markdown 由 pre-commit 的 prettier 钩子统一格式（配置见 `.prettierrc.yaml`），不手工对齐表格；钩子改写文件后需重新 `git add`。
- Python 3.12+；使用类型注解与 Google 风格 docstring。

## 测试范围

- 默认**不要**跑全量 `uv run pytest`：先从本次 diff 选出相关测试再跑，具体选法见 `.agents/skills/pre-pr-checks/SKILL.md`。
- 任何范围都固定带上 `uv run pytest tests/architecture`（秒级，守全局不变量）。
- 共享层改动一律全量：根配置（`pyproject.toml`、`uv.lock`）、`tests/conftest.py`、`tests/fixtures/**`（若存在），以及被多个模块依赖的公共代码；项目在此追加自己的共享层路径。拿不准时也跑全量。
- 单个模块的改动只跑它自己的测试；没有对应测试时跑全量。
- 只改文档（`docs/**`、`AGENTS.md` 等 `*.md`、`.agents/skills/**`）不跑 pytest；改 `.agents/notes/` 额外跑 `uv run pytest tests/architecture/test_agent_notes.py`。
- 本地没跑全量的 PR，在 `Testing` 里写清实际跑的范围，没跑的明说。

## Git 与 Pull Request

- 所有合并通过 pull request；除 PR 流程外，不要直接合并到 `main`。
- 提交信息遵循 Conventional Commits。
- 创建、更新或合并 pull request 前，按 `.agents/skills/pre-pr-checks/SKILL.md` 执行。
- **合并前必须重新 `git fetch` 并 `rebase` 目标分支**：PR 开着期间目标分支会前进，创建 PR 时同步过不算数；落后就先 rebase 再合并。
- 一个 PR 对应一个独立 worktree 和一个临时分支；不在同一工作区里切分支处理多个 PR。
- PR 合并后，若该工作区与分支不再使用，立即清理 worktree、本地分支和远端临时分支；判据与命令见 `pre-pr-checks` 的「合并后清理」。
- 长期分支只有 `main`，不适用清理；项目另有长期分支时在此追加。从未开过 PR 的分支（如实验分支）同样不适用。

## 文档

- 文档按信息来源分层：`docs/external/` 放非本仓库开发者来源的事实，`docs/internal/` 放本仓库开发者产出的设计与决策；协议与文件职责见 `docs/AGENTS.md`。
- **对话中的更新义务**：用户在对话中给出的事实或裁定，必须在当轮写入对应文档，不能只回答在聊天里；写之前先读 `docs/AGENTS.md`（含该写在哪个工作区）。
- 对外契约（接口、CLI、配置、数据格式）变更时，在同一 PR 内同步更新对应文档。

## 决策记录

- 长期有效、代码和测试解释不了"为什么"的决策，写进 `.agents/notes/`；未定案的不写，定案落地时和代码放同一个 PR。格式与生命周期见 `.agents/notes/README.md`。

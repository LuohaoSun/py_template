# My Awesome Project

My awesome project description.

## Features

- **⚡️ Modern Tooling**: `uv` for fast dependency management.
- **🛡️ Code Quality**: `ruff` (lint/format), `pyright` (types), `prettier` (markdown), and `pre-commit` hooks.
- **🐳 Docker Optimized**: Multi-stage builds, cache mounts, and cross-platform support.
- **✨ Dev Experience**: Ready-to-use `dev` container with code-server.
- **🤖 Agent Friendly**: `AGENTS.md` conventions, on-demand skills, decision notes, and a one-PR-one-worktree workflow.

## Using this Template

To initialize a new project from this template:

1.  **Get the Code**: Download the repository as a ZIP file and extract it, or click **"Use this template"**.
2.  **Initialize**: Run the following command to rename the project and install dependencies:

```bash
make init NAME=your-project-name PKG=your_package_name
```

This command will:

- Rename `src/my_lib` to `src/your_package_name`.
- Update project metadata in `pyproject.toml`.
- Install dependencies and pre-commit hooks.

3.  **Update Documentation**: Update the title and description in this `README.md`, then work through the checklist in [协作约定](#协作约定).

## 协作约定

模板自带一套 agent 协作约定。本节写给模板使用者，新项目完成清单后可以删除。

**模板自有**（改进以模板为准；GitHub 模板没有上游同步，已生成的项目需要手工拷贝更新）：

- `CLAUDE.md`：一行 `@AGENTS.md`，让 Claude Code 读取 `AGENTS.md`。
- `.agents/skills/pre-pr-checks/SKILL.md`：PR 前检查、一个 PR 一个工作区、合并后清理。
- `.agents/notes/README.md`：决策记录规范。
- `tests/architecture/test_agent_notes.py`：决策记录格式检查。

**项目自有**（生成后随项目改写）：

- `AGENTS.md`：补上项目自己的共享层路径、长期分支（如有）和架构约束。
- `docs/AGENTS.md`：把示例登记表改成项目实际的类别、业务域与文件；文档按需创建，不预置空文件。
- `README.md`。

**新项目清单**：

1. 在 GitHub 仓库设置里开启 **Automatically delete head branches**（合并后自动删除分支）；这是仓库设置，模板文件带不过去。
2. 按上面「项目自有」的清单改写 `AGENTS.md` 与 `docs/AGENTS.md`。

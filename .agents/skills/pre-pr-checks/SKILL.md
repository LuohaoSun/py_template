---
name: pre-pr-checks
description: Use before creating, updating, or merging a pull request, and after a PR is merged. Opens one dedicated worktree per PR, syncs with the target branch, selects the smallest pytest scope from the branch diff, runs the repository's required checks, and cleans up the worktree and branches once the PR is merged.
---

# PR 前检查与合并后清理

创建、更新或合并 PR 前执行，PR 合并后收尾。目标：仓库要求的检查一个不少，pytest 只跑本次 diff 覆盖的范围；共享层或不确定时跑全量；一个 PR 一个工作区，合并后不留残骸。

**合并前必须重跑第 1 步**：PR 开着期间目标分支会继续前进，创建 PR 时同步过不代表合并时还同步。不要拿「创建时已经 rebase 过」当理由跳过。

先读根 `AGENTS.md`；改动的目录里有自己的 `AGENTS.md` 时一并读（例如改 `docs/` 读 `docs/AGENTS.md`）。

## 0. 一个 PR 一个工作区

何时建、主工作区的限制见根 `AGENTS.md`「Git 与 Pull Request」；建法：

```bash
git fetch origin main
git worktree add -b <分支> <路径> origin/main
```

- 路径与分支名自定，不作统一规定。
- 一个 PR 对应一个 worktree 和一个临时分支；不在同一工作区里切分支处理多个 PR。
- 新分支以 `origin/main` 为起点，上游会被设成 `origin/main`；首次推送用 `git push -u origin HEAD`，否则 `git push` 会因上游与分支名不一致而拒绝。

## 1. 同步目标分支

在当前 PR 分支上执行；先把未提交的改动提交（提交信息遵循 Conventional Commits）。**不要用 stash**：stash 在所有 worktree 之间共享，并行处理多个 PR 时会串。

```bash
BASE=origin/main
git fetch origin main
git rebase "$BASE"
```

`BASE` 用 PR 的实际目标分支；默认 `origin/main`。rebase 冲突时停下解决，不要带着冲突继续。

**这一节在合并前要再执行一次**。合并前的最小核验，不通过就先 rebase：

```bash
git fetch origin main
git merge-base --is-ancestor origin/main HEAD && echo "已同步" || echo "落后目标分支，先 rebase"
```

核对的对象是**要合并的那条分支的最新提交**（远端 head），不是本地缓存的分支名；`gh pr view <n> --json mergeStateStatus` 显示 `BEHIND` 时同理。

## 2. 收集 diff

```bash
{ git diff --name-only --diff-filter=ACMR "$BASE"...HEAD
  git diff --name-only --diff-filter=ACMR
  git diff --cached --name-only --diff-filter=ACMR
  git ls-files --others --exclude-standard
} | sort -u
```

未提交和未跟踪文件也要算进去。

## 3. 选 pytest 范围

根 `AGENTS.md`「测试范围」是硬规则，本节给具体选法。先选范围再跑，不要先跑全量再回头挑；拿不准就跑全量。

无论选中哪个范围，都追加 `tests/architecture`（秒级，守全局不变量）。

**共享层一律全量**：

- 根配置：`pyproject.toml`、`uv.lock`
- `tests/conftest.py`、`tests/fixtures/**`（若存在）
- 被多个模块依赖的公共代码（项目在此追加具体路径）

**单个模块的改动，先找它现有的测试**：

```bash
ls tests/<module> tests/test_<module>*.py 2>/dev/null
grep -rl "<module>" tests --include='test_*.py'
```

找到什么跑什么；没有对应测试时跑全量。

**其他情况**：

- 只改 `docs/**`、`*.md`、`.agents/skills/**` → 不跑 pytest，只跑改动文件的 pre-commit hook；改 `.agents/notes/` 时额外跑 `uv run pytest tests/architecture/test_agent_notes.py`。
- 跨 2 个以上模块，或不确定 → 全量。

用明确的测试路径，不要用 `pytest -k` 在整个套件上假装最小。

## 4. 跑检查

```bash
uv sync --group dev
# 只传改动文件；--all-files 会扫到仓库里已跟踪的大文件
uv run pre-commit run --files <changed files>
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest <上一步选中的范围>
uv build --wheel --out-dir dist
```

`pre-commit` 可能自动修复格式或 notebook；修复后重跑后面的检查。`uv build` 用来确认包仍可打包，不要省。

## 5. 报告

在 PR 的 `Testing` 写实际跑过的命令；在 `<details><summary>Proof</summary>` 附输出、截图、日志或录屏。没跑的说没跑；本地没跑全量的，写明实际范围与原因。

## 6. 合并后清理

触发点是确认 PR 已合并之后，由 agent 在这一步执行，不要等人想起来。**全部满足才清理**；任何一项不满足就不删，说明哪项没过，交给用户定：

1. PR 已合并，以托管平台上的 PR 状态为准（GitHub：`gh pr view <n> --json state,mergedAt`）；没有 CLI 的平台退回 `git fetch` 后的祖先判断，判断不了就交给用户。
2. worktree 无未提交、未跟踪改动。
3. 分支无未推送提交。
4. 没有以该分支为基底的后继 PR。
5. 不是主工作区，没被 lock。

范围：只清理**本 PR 对应的那一个**工作区与分支，不动别的 PR、别人的、被 lock 的。根 `AGENTS.md` 列出的长期分支和从未开过 PR 的分支不适用。PR 被关闭但未合并的同样算候选，但必须用户明确点头才删，因为会丢掉未合并的工作。

位置：在主工作区或任一其他工作区里做，不在待删工作区里删自己。会话所在目录恰好就是待删工作区时，不自删，只给出可直接执行的命令，由用户确认。

顺序：

```bash
git fetch --prune
git worktree remove <路径>        # 不加 --force：有未提交改动或被 lock 时 git 会拒绝
git branch -d <分支>              # 被拒且 PR 已合并（squash / rebase 合并后分支不是祖先）才改用 -D
git push origin --delete <分支>   # 远端分支仍在才执行；仓库开启「合并后自动删除分支」时通常已删
git worktree prune
```

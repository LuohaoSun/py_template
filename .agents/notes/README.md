# Agent Notes

决策记录：跨模块、长期有效、代码和测试解释不了"为什么"的决定记在这里。

本目录只负责"为什么"。规则本身留在根 `AGENTS.md`，当前有效的事实与设计留在 `docs/`。

## 适用范围

仓库内跨模块、长期有效的决策。局部实现细节不写。

## 什么时候写

按顺序问四个问题：

1. 半年后别人做相关改动时，这条理由还会影响判断吗？不会 → 不写。
2. 代码、测试或 docstring 已经能说清吗？能 → 不写。
3. 它跨模块、改契约，或约束了后续实现吗？不是 → 不写。
4. 已经定案并落地了吗？没有 → 先不写，等定案再写。

不写：局部实现细节、重命名、格式化、依赖升级、明显 bug 修复。

已裁决的事项：`docs/` 里对应的文档改写为当前有效口径（见 `docs/AGENTS.md`），理由写在这里；尚未定案的仍留在文档的待确认项，不写 note。

## 路径与命名

```text
.agents/notes/YYYY-MM-DD-<topic>.md
```

日期取第一次提出那天，不是实现那天；topic 用英文小写短横线。

## 格式

首行固定是 `# Agent Note: <中文标题>`，空一行，第三行写一句话结论，再空一行进入正文：

```markdown
# Agent Note: 任务重试策略

失败任务最多重试三次，且只在幂等步骤上重试

## Problem

...

## Decision

...

## Alternatives considered

...

## Consequences

...
```

必备小节顺序固定为 `Problem` / `Decision` / `Alternatives considered` / `Consequences`，不写 `Proposal`、`Plan`、`Acceptance criteria` 这类提案语气的小节。

`Alternatives considered` 必须非空，每个真实考虑过的选项一段，以 **粗体** 开头。想不出替代方案，通常说明这个决策还没到需要记录的程度。

## 生命周期

- 决策落地时写，和代码放同一个 PR；未定案的不写。
- 被取代：新 note 正文写 `Supersedes: <路径>`，旧 note 在结论下加 `Superseded by: <路径>`，文件不移动。路径相对仓库根目录，不加反引号。
- 完全过时：直接删，git 里有历史。

## 检查

```bash
uv run pytest tests/architecture/test_agent_notes.py
```

检查路径、文件名、首行、必备小节与 `Supersedes` 链接。

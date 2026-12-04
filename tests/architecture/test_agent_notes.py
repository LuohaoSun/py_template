"""Architecture checks for the agent-note decision log."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import re

REPOSITORY_ROOT = Path(__file__).parents[2]
NOTES_ROOT = REPOSITORY_ROOT / ".agents" / "notes"

NOTE_FILENAME = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})-(?P<topic>[a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
REQUIRED_SECTIONS = ("## Problem", "## Decision", "## Alternatives considered", "## Consequences")
FORBIDDEN_SECTIONS = ("## Proposal", "## Plan", "## Acceptance criteria")


def note_paths() -> list[Path]:
    """Return every note file, excluding the directory README."""
    return sorted(path for path in NOTES_ROOT.glob("*.md") if path.name != "README.md")


def heading_position(text: str, heading: str) -> int:
    """Return the start offset of one level-two heading, or -1 when absent."""
    match = re.search(rf"^{re.escape(heading)}$", text, flags=re.MULTILINE)
    return match.start() if match else -1


def section_body(text: str, heading: str) -> str:
    """Return the text between one level-two heading and the next."""
    start = heading_position(text, heading)
    assert start != -1, f"missing {heading}"
    remainder = text[start + len(heading) :]
    next_heading = re.search(r"^## ", remainder, flags=re.MULTILINE)
    return remainder[: next_heading.start()] if next_heading else remainder


def test_note_files_follow_the_layout() -> None:
    """Every note uses a dated, kebab-case name with a title and one-line summary."""
    assert (NOTES_ROOT / "README.md").is_file()

    for path in note_paths():
        match = NOTE_FILENAME.fullmatch(path.name)
        assert match is not None, f"{path}: expected YYYY-MM-DD-kebab-topic.md"
        date.fromisoformat(match["date"])

        lines = path.read_text(encoding="utf-8").splitlines()
        assert lines[0].startswith("# Agent Note: "), f"{path}: first line must be '# Agent Note: <title>'"
        assert lines[0][len("# Agent Note: ") :].strip(), f"{path}: note title is empty"
        assert len(lines) > 2 and lines[1] == "", f"{path}: expected a blank line after the title"
        assert lines[2].strip(), f"{path}: expected a one-line summary after the title"
        assert not lines[2].startswith("#"), f"{path}: summary must not be a heading"


def test_note_sections_are_complete_and_ordered() -> None:
    """Each note uses the decision-record sections in the documented order."""
    for path in note_paths():
        text = path.read_text(encoding="utf-8")

        positions = []
        for section in REQUIRED_SECTIONS:
            position = heading_position(text, section)
            assert position != -1, f"{path}: missing {section}"
            positions.append(position)
        assert positions == sorted(positions), f"{path}: sections are out of order"
        assert section_body(text, "## Alternatives considered").strip(), f"{path}: Alternatives considered is empty"

        for section in FORBIDDEN_SECTIONS:
            assert heading_position(text, section) == -1, f"{path}: notes must not use {section}"


def test_supersession_pointers_resolve() -> None:
    """Supersedes and Superseded by pointers keep pointing at existing notes."""
    for path in note_paths():
        text = path.read_text(encoding="utf-8")
        for key in ("Supersedes", "Superseded by"):
            for target in re.findall(rf"^{key}: (?P<target>\S+)$", text, flags=re.MULTILINE):
                assert (REPOSITORY_ROOT / target).is_file(), f"{path}: {key} target missing: {target}"

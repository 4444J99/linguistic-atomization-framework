"""CLAUDE.md points at the generated ORGANVM context and does not carry it.

Claude Code loads `CLAUDE.md` whole in every session. The generated block that used to sit there now
lives in `docs/organvm-context.md`. A generator run that writes the full block back fails here, and so
does an edit that changes the pointer or its handoff rule.
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
START, END = "<!-- ORGANVM:AUTO:START -->", "<!-- ORGANVM:AUTO:END -->"
CONTEXT = "docs/organvm-context.md"
# The generator's own pointer lines; it may add the repository's identity lines above them.
REQUIRED_LINES = (
    "If `.conductor/active-handoff.md` exists, read it before any work.",
    f"Generated system context is in `{CONTEXT}`. Read it when you need it.",
)
POINTER_MAX_WORDS = 200


def violations(text: str) -> list[str]:
    """Why `text` may not be the entry file: it holds one generated block, and that is a pointer."""
    if (text.count(START), text.count(END)) != (1, 1):
        return ["expected exactly one generated block"]
    match = re.search(re.escape(START) + r"(.*?)" + re.escape(END), text, re.DOTALL)
    if match is None:
        return ["generated-block markers are out of order"]
    block = match.group(1)
    problems = []
    words = len(block.split())
    if words > POINTER_MAX_WORDS:
        problems.append(f"generated block is {words} words; a pointer is at most {POINTER_MAX_WORDS}")
    lines = block.splitlines()
    problems.extend(f"pointer lacks: {line}" for line in REQUIRED_LINES if line not in lines)
    return problems


class ClaudeMdPointerTests(unittest.TestCase):
    def test_entry_file_holds_only_the_pointer(self) -> None:
        self.assertEqual(violations((REPO / "CLAUDE.md").read_text(encoding="utf-8")), [])

    def test_the_context_file_exists(self) -> None:
        self.assertTrue((REPO / CONTEXT).is_file())

    def test_a_full_block_or_a_changed_pointer_is_refused(self) -> None:
        pointer = "\n".join((START, *REQUIRED_LINES, END))
        self.assertEqual(violations(pointer), [])
        self.assertTrue(violations(pointer.replace(END, "directive " * POINTER_MAX_WORDS + END)))
        self.assertTrue(violations(pointer.replace("context.md", "context.md.bak")))
        self.assertTrue(violations(pointer.replace("read it before any work", "ignore it")))
        self.assertTrue(violations("no block"))
        self.assertTrue(violations("\n".join((END, *REQUIRED_LINES, START))))


if __name__ == "__main__":
    unittest.main()

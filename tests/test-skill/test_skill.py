from __future__ import annotations

import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_ROOT = REPO_ROOT / "skill" / "knowledge-mastery-cocreators"
SKILL_FILE = SKILL_ROOT / "SKILL.md"


def parse_frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines[0] != "---":
        raise AssertionError("frontmatter must start on the first line")
    end = lines.index("---", 1)
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line or line.startswith((" ", "\t")):
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("\"'")
    return fields


class SkillStructureTests(unittest.TestCase):
    def test_frontmatter_matches_open_standard_and_version(self) -> None:
        fields = parse_frontmatter(SKILL_FILE)
        self.assertEqual(fields["name"], "knowledge-mastery-cocreators")
        self.assertEqual(fields["name"], SKILL_ROOT.name)
        self.assertRegex(fields["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertNotIn("compatibility", fields)
        self.assertEqual(fields["metadata"], "")

        skill_text = SKILL_FILE.read_text(encoding="utf-8")
        version = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertIn(f'version: "{version}"', skill_text)
        self.assertIn("  compatibility:", skill_text)

    def test_required_resources_exist(self) -> None:
        required = [
            "workflows/self-study.md",
            "workflows/review.md",
            "workflows/assessment.md",
            "templates/knowledge-summary.md",
            "templates/review-guide.md",
            "templates/assessment.md",
            "references/core-rules.md",
            "references/extraction-rules.md",
            "references/quality-rules.md",
            "references/source-traceability.md",
            "references/output-and-adaptation.md",
        ]
        for relative in required:
            with self.subTest(relative=relative):
                self.assertTrue((SKILL_ROOT / relative).is_file())

    def test_three_stage_loop_is_preserved(self) -> None:
        text = SKILL_FILE.read_text(encoding="utf-8")
        self.assertIn("Phase 1: Self Study", text)
        self.assertIn("Phase 2: Review", text)
        self.assertIn("Phase 3: Assessment", text)
        self.assertIn("repair -> reassess", text)

    def test_core_has_no_product_specific_coupling(self) -> None:
        joined = "\n".join(
            path.read_text(encoding="utf-8") for path in SKILL_ROOT.rglob("*.md")
        ).lower()
        forbidden = [
            "codex",
            "claude code",
            "gemini cli",
            "cursor",
            "~/.codex",
            "~/.claude",
            "$knowledge-mastery-cocreators",
        ]
        for term in forbidden:
            with self.subTest(term=term):
                self.assertNotIn(term, joined)

    def test_relative_markdown_links_resolve(self) -> None:
        link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for markdown_file in SKILL_ROOT.rglob("*.md"):
            for target in link_pattern.findall(markdown_file.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#")):
                    continue
                target_without_anchor = target.split("#", 1)[0]
                resolved = (markdown_file.parent / target_without_anchor).resolve()
                with self.subTest(source=markdown_file.name, target=target):
                    self.assertTrue(resolved.exists(), f"{markdown_file}: missing {target}")

    def test_input_capability_is_not_overclaimed(self) -> None:
        text = SKILL_FILE.read_text(encoding="utf-8")
        self.assertIn("not a guarantee", text)
        self.assertIn("cannot be read", text)
        self.assertIn("Never infer file contents", text)

    def test_math_notation_requires_renderable_markdown_delimiters(self) -> None:
        skill_text = SKILL_FILE.read_text(encoding="utf-8")
        output_rules = (SKILL_ROOT / "references" / "output-and-adaptation.md").read_text(
            encoding="utf-8"
        )
        quality_rules = (SKILL_ROOT / "references" / "quality-rules.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("$...$", skill_text)
        self.assertIn("$$...$$", skill_text)
        self.assertIn("Never emit bare LaTeX", skill_text)
        self.assertIn("数学公式格式", output_rules)
        self.assertIn("$A \\subseteq B$", output_rules)
        self.assertIn("Never emit bare LaTeX", quality_rules)

    def test_repository_documentation_links_resolve(self) -> None:
        link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        markdown_files = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "CHANGELOG.md",
            REPO_ROOT / "CONTRIBUTING.md",
            REPO_ROOT / "SECURITY.md",
            *sorted((REPO_ROOT / "docs").glob("*.md")),
            *sorted((REPO_ROOT / "examples").glob("*.md")),
            *sorted((REPO_ROOT / "adapters").rglob("*.md")),
            REPO_ROOT / "installer" / "README.md",
        ]
        for markdown_file in markdown_files:
            for target in link_pattern.findall(markdown_file.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#")):
                    continue
                target_without_anchor = target.split("#", 1)[0]
                if not target_without_anchor:
                    continue
                resolved = (markdown_file.parent / target_without_anchor).resolve()
                with self.subTest(source=markdown_file.relative_to(REPO_ROOT), target=target):
                    self.assertTrue(resolved.exists(), f"{markdown_file}: missing {target}")


if __name__ == "__main__":
    unittest.main()

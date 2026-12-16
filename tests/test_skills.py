from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from aitalksnow.skills import detect_channel, list_skills, load_skill, skill_id_for_path


class SkillTests(unittest.TestCase):
    def test_paper_sharing_manifest(self) -> None:
        skill = load_skill("paper-sharing")
        self.assertEqual(
            skill.required_sections,
            ("研究背景", "研究动机", "研究方法", "实验分析", "结论"),
        )
        self.assertEqual(skill.optional_sections, ("局限性",))
        self.assertEqual(skill.channels, ("wechat",))
        self.assertIn("paper-sharing", [candidate.id for candidate in list_skills()])

    def test_product_sharing_manifest(self) -> None:
        skill = load_skill("product-sharing")
        self.assertEqual(
            skill.required_sections,
            ("产品背景", "核心机制", "使用方式", "性能与安全", "边界与开放"),
        )
        self.assertIn("source_url", skill.required_metadata)
        self.assertIn("product_name", skill.required_metadata)
        self.assertEqual(skill.optional_sections, ())
        self.assertFalse(skill.channel("wechat").get("allow_markdown_tables", True))
        self.assertIn("product-sharing", [candidate.id for candidate in list_skills()])

    def test_style_skill_is_vendored_humanizer(self) -> None:
        project_root = Path(__file__).resolve().parents[1]
        skill = load_skill("paper-sharing")
        self.assertEqual(skill.manifest.get("style_skill"), "humanizer-zh")
        skill_file = project_root / ".dsh" / "skills" / "humanizer-zh" / "SKILL.md"
        self.assertTrue(skill_file.is_file())
        self.assertIn("name: humanizer-zh", skill_file.read_text(encoding="utf-8"))
        self.assertFalse((project_root / ".dsh" / "skills" / "de-ai-cn").exists())

    def test_channel_is_detected_from_suffix(self) -> None:
        skill = load_skill("paper-sharing")
        self.assertEqual(detect_channel(Path("drafts/2026-01-01-x.md"), skill), "wechat")

    def test_frontmatter_skill_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "draft.md"
            path.write_text("---\nskill: paper-sharing\ntitle: x\n---\n", encoding="utf-8")
            self.assertEqual(skill_id_for_path(path), "paper-sharing")


if __name__ == "__main__":
    unittest.main()

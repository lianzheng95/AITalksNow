from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from aitalksnow.drafts import Draft, build_new_draft, validate_draft
from aitalksnow.renderer import render_article_content, render_file, render_image, render_table


VALID_DRAFT = """---
status: review
skill: paper-sharing
title: 测试论文精读
paper_title: Test Paper
paper_url: https://example.com/paper
venue: ICLR
authors: Example Lab
date: 2026-04-26
slug: test-paper
wechat_author: AITalksNow
digest: 一篇测试稿件。
---

# 测试论文精读

## 一、研究背景

### 1.1 背景内容

背景内容。

## 二、研究动机

### 2.1 动机内容

动机内容。

## 三、研究方法

### 3.1 方法内容

方法内容。

![图1：方法概览](../assets/2026-04-26-test-paper/figure-1.png)

## 四、实验分析

### 4.1 实验内容

实验内容。

| 模型 | 指标A |
| --- | --- |
| Base | 1.0 |
| Finetuned | 2.0 |

### 4.2 局限性

不足内容。

## 五、结论

### 5.1 结论内容

结论内容。
"""

VALID_PRODUCT_DRAFT = """---
status: review
title: 测试产品解读
product_name: Test Product
source_url: https://example.com/product
organization: Example Lab
date: 2026-04-26
slug: test-product
skill: product-sharing
---

# 测试产品解读

首段摘要。

## 一、产品背景

### 1.1 背景内容

背景内容。

## 二、核心机制

### 2.1 机制内容

机制内容。

## 三、使用方式

### 3.1 使用内容

![图1：产品界面](../assets/2026-04-26-test-product/figure-1.png)

## 四、性能与安全

### 4.1 性能内容

性能内容。

## 五、边界与开放

### 5.1 边界内容

边界内容。
"""


def write_fixture(
    text: str,
    slug: str = "test-paper",
) -> tuple[tempfile.TemporaryDirectory, Path]:
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    draft_dir = root / "drafts"
    asset_dir = root / "assets" / f"2026-04-26-{slug}"
    draft_dir.mkdir()
    asset_dir.mkdir(parents=True)
    (asset_dir / "figure-1.png").write_bytes(b"placeholder")
    draft_path = draft_dir / f"2026-04-26-{slug}.md"
    draft_path.write_text(text, encoding="utf-8")
    return tmp, draft_path


class DraftTests(unittest.TestCase):
    def test_image_width_suffix_is_applied(self) -> None:
        html = render_image("图1：方法概览{width=90%}", "../assets/x.png")
        self.assertIn("max-width:90%", html)
        self.assertNotIn("{width=90%}", html)
        self.assertIn("图1：方法概览", html)

    def test_validate_and_render(self) -> None:
        tmp, draft_path = write_fixture(VALID_DRAFT)
        try:
            root = Path(tmp.name)
            self.assertEqual(validate_draft(draft_path), [])
            out_path = root / "out.html"
            render_file(draft_path, out_path)
            html = out_path.read_text(encoding="utf-8")
            self.assertIn("测试论文精读", html)
            self.assertIn("<figure", html)
            self.assertIn("<table", html)
            self.assertIn("width:100%", html)
            self.assertIn("overflow-x:auto", html)
            self.assertNotIn("左右滑动查看完整表格", html)
            self.assertNotIn("来源：", html)
            self.assertIn("局限性", html)
        finally:
            tmp.cleanup()

    def test_four_column_table_scrolls_horizontally(self) -> None:
        html = render_table(
            [
                "| 方法 | TGC 正常 / 挑战 | SGC 正常 / 挑战 | 平均 |",
                "|---|---|---|---|",
                "| ReAct | 63.7 / 41.5 | 42.9 / 21.6 | 42.4 |",
            ]
        )
        self.assertIn("<table", html)
        self.assertIn("<colgroup>", html)
        self.assertIn("width:100%", html)
        self.assertIn("overflow-x:auto", html)
        self.assertIn("min-width:640px", html)
        self.assertIn("左右滑动查看完整表格", html)

    def test_wide_table_stays_scrollable(self) -> None:
        html = render_table(
            [
                "| 方法 | A | B | C | D | 平均 |",
                "|---|---|---|---|---|---|",
                "| ReAct | 1 | 2 | 3 | 4 | 5 |",
            ]
        )
        self.assertIn("<table", html)
        self.assertIn("overflow-x:auto", html)
        self.assertIn("min-width:960px", html)
        self.assertIn("左右滑动查看完整表格", html)
        self.assertIn("ReAct", html)

    def test_two_column_table_has_no_scroll_hint(self) -> None:
        html = render_table(
            [
                "| 方法 | 平均 |",
                "|---|---|",
                "| ReAct | 42.4 |",
            ]
        )
        self.assertIn("min-width:320px", html)
        self.assertNotIn("左右滑动查看完整表格", html)

    def test_original_table_image_is_plain_image(self) -> None:
        html = render_image("原论文 Table 1：AppWorld 智能体基准结果", "../assets/example/table-1.png")
        self.assertIn("<figure", html)
        self.assertIn("<img", html)
        self.assertIn("max-width:100%", html)
        self.assertNotIn("overflow-x:auto", html)
        self.assertNotIn("左右滑动查看完整表格", html)
        self.assertIn("原论文 Table 1：AppWorld 智能体基准结果", html)

    def test_citation_renders_as_two_column_table(self) -> None:
        draft = Draft(
            metadata={},
            body="> **标题**：Long paper title\n> **作者**：Author One, Author Two, Author Three, et al.\n",
        )
        html = render_article_content(draft)
        self.assertIn("<table", html)
        self.assertIn("标题：</td><td", html)
        self.assertIn("Long paper title</td>", html)
        self.assertIn("作者：</td><td", html)
        self.assertIn("Author One, Author Two, Author Three, et al.</td>", html)
        self.assertNotIn("white-space:nowrap\"><strong>", html)

    def test_missing_required_section_is_reported(self) -> None:
        tmp, draft_path = write_fixture(VALID_DRAFT.replace("## 二、研究动机", "## 二、动机"))
        try:
            errors = validate_draft(draft_path)
            self.assertTrue(any("Missing required section: ## 研究动机" in error for error in errors))
        finally:
            tmp.cleanup()

    def test_limitations_must_be_a_subsection(self) -> None:
        broken = VALID_DRAFT.replace("### 4.2 局限性", "## 局限性")
        tmp, draft_path = write_fixture(broken)
        try:
            errors = validate_draft(draft_path)
            self.assertTrue(any("Optional section 局限性 must be an H3 subsection" in error for error in errors))
        finally:
            tmp.cleanup()

    def test_wechat_draft_requires_subsections(self) -> None:
        broken = VALID_DRAFT.replace("### 1.1 背景内容\n\n", "")
        tmp, draft_path = write_fixture(broken)
        try:
            errors = validate_draft(draft_path)
            self.assertTrue(any("needs at least one H3 subsection" in error for error in errors))
        finally:
            tmp.cleanup()

    def test_new_draft_has_five_sections(self) -> None:
        filename, content = build_new_draft(
            title="Test Paper",
            paper_url="https://example.com/paper",
            venue="ICLR",
            authors="Example Lab",
            slug="test-paper",
            draft_date="2026-04-26",
        )
        self.assertEqual(filename, "2026-04-26-test-paper.md")
        for section in ("研究背景", "研究动机", "研究方法", "实验分析", "结论"):
            self.assertIn(f"、{section}\n", content)
        self.assertIn("skill: paper-sharing", content)

    def test_product_draft_validates_and_rejects_markdown_table(self) -> None:
        tmp, draft_path = write_fixture(VALID_PRODUCT_DRAFT, slug="test-product")
        try:
            self.assertEqual(validate_draft(draft_path), [])
            table = "\n| 指标 | 数值 |\n|---|---|\n| A | 1 |\n"
            draft_path.write_text(VALID_PRODUCT_DRAFT + table, encoding="utf-8")
            errors = validate_draft(draft_path)
            self.assertTrue(any("Markdown tables are not allowed for product-sharing" in error for error in errors))
        finally:
            tmp.cleanup()

    def test_product_new_draft_uses_manifest_metadata(self) -> None:
        filename, content = build_new_draft(
            title="Skydive 产品解读",
            source_url="https://example.com/skydive",
            product_name="Skydive",
            organization="OpenAI",
            slug="skydive",
            draft_date="2026-12-16",
            skill_id="product-sharing",
            extra_metadata={"announced_at": "2026-12-14", "platform": "macOS"},
        )
        self.assertEqual(filename, "2026-12-16-skydive.md")
        for section in ("产品背景", "核心机制", "使用方式", "性能与安全", "边界与开放"):
            self.assertIn(f"、{section}\n", content)
        self.assertIn("skill: product-sharing", content)
        self.assertIn("product_name: Skydive", content)
        self.assertIn("source_url: https://example.com/skydive", content)
        self.assertIn("announced_at: 2026-12-14", content)
        self.assertNotIn("paper_title:", content)
        self.assertNotIn("paper_url:", content)

    def test_new_draft_reports_missing_skill_metadata(self) -> None:
        with self.assertRaisesRegex(ValueError, "Missing metadata for product-sharing"):
            build_new_draft(
                title="Skydive",
                source_url="https://example.com/skydive",
                organization="OpenAI",
                skill_id="product-sharing",
            )

    def test_legacy_package_import(self) -> None:
        from wechat_paper_bot.drafts import validate_draft as legacy_validate

        self.assertEqual(legacy_validate, validate_draft)


if __name__ == "__main__":
    unittest.main()

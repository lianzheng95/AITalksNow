from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from aitalksnow.cli import main


class CliTests(unittest.TestCase):
    def test_list_skills_includes_both_scenes(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["list-skills"]), 0)
        self.assertIn("paper-sharing", output.getvalue())
        self.assertIn("product-sharing", output.getvalue())
        self.assertIn("产品背景 / 核心机制", output.getvalue())

    def test_new_product_draft_accepts_extra_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(StringIO()):
                self.assertEqual(
                    main(
                        [
                            "new-draft",
                            "--skill",
                            "product-sharing",
                            "--title",
                            "Skydive 产品解读",
                            "--source-url",
                            "https://example.com/skydive",
                            "--product-name",
                            "Skydive",
                            "--organization",
                            "OpenAI",
                            "--meta",
                            "announced_at=2026-12-14",
                            "--slug",
                            "skydive",
                            "--date",
                            "2026-12-16",
                            "--out-dir",
                            tmp,
                        ]
                    ),
                    0,
                )
            content = (Path(tmp) / "2026-12-16-skydive.md").read_text(encoding="utf-8")
        self.assertIn("skill: product-sharing", content)
        self.assertIn("announced_at: 2026-12-14", content)
        self.assertIn("## 五、边界与开放", content)


if __name__ == "__main__":
    unittest.main()

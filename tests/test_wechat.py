from __future__ import annotations

import os
import unittest
from pathlib import Path
from unittest.mock import patch

from aitalksnow.drafts import Draft
from aitalksnow.wechat import (
    WeChatConfig,
    build_article_payload,
    default_thumb_path_for_draft,
    load_config,
)


class WeChatUploadTests(unittest.TestCase):
    def test_load_config_does_not_require_thumb(self) -> None:
        env = {
            "WECHAT_APPID": "test-appid",
            "WECHAT_APPSECRET": "test-secret",
            "WECHAT_THUMB_MEDIA_ID": "",
            "WECHAT_THUMB_MEDIA_PATH": "",
            "WECHAT_AUTHOR": "Tester",
        }
        with patch.dict(os.environ, env, clear=False):
            config = load_config()
        self.assertEqual(config.appid, "test-appid")
        self.assertEqual(config.appsecret, "test-secret")
        self.assertEqual(config.thumb_media_id, "")

    def test_article_payload_respects_wechat_limits(self) -> None:
        draft = Draft(
            metadata={
                "title": "T" * 40,
                "wechat_author": "A" * 20,
                "digest": "D" * 140,
                "paper_url": "https://example.com/paper",
            },
            body="正文",
        )
        config = WeChatConfig(appid="x", appsecret="y", thumb_media_id="thumb")
        payload = build_article_payload(draft, config, "<p>content</p>")
        self.assertEqual(len(payload["title"]), 32)
        self.assertEqual(len(payload["author"]), 16)
        self.assertEqual(len(payload["digest"]), 120)
        self.assertEqual(payload["content"], "<p>content</p>")
        self.assertEqual(payload["content_source_url"], "https://example.com/paper")

    def test_article_payload_prefers_source_url(self) -> None:
        draft = Draft(
            metadata={
                "title": "Skydive 产品解读",
                "source_url": "https://example.com/skydive",
                "paper_url": "https://example.com/paper",
            },
            body="正文",
        )
        config = WeChatConfig(appid="x", appsecret="y", thumb_media_id="thumb")
        payload = build_article_payload(draft, config, "<p>content</p>")
        self.assertEqual(payload["content_source_url"], "https://example.com/skydive")

    def test_default_thumb_path(self) -> None:
        draft = Draft(metadata={"date": "2026-12-14", "slug": "ace"}, body="")
        path = default_thumb_path_for_draft(draft)
        self.assertEqual(path, Path(__file__).resolve().parents[1] / "assets" / "2026-12-14-ace" / "thumb.jpg")


if __name__ == "__main__":
    unittest.main()

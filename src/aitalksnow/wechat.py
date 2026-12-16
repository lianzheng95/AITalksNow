from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import mimetypes
import os
import re
import time
from typing import Any
from urllib import parse, request

from .drafts import Draft, find_images, parse_draft, resolve_image_path
from .env import load_env_file
from .renderer import render_article_content


ROOT = Path(__file__).resolve().parents[2]
TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
UPLOAD_IMAGE_URL = "https://api.weixin.qq.com/cgi-bin/media/uploadimg"
ADD_MATERIAL_URL = "https://api.weixin.qq.com/cgi-bin/material/add_material"
ADD_DRAFT_URL = "https://api.weixin.qq.com/cgi-bin/draft/add"


@dataclass
class WeChatConfig:
    appid: str
    appsecret: str
    thumb_media_id: str = ""
    thumb_media_path: str = ""
    author: str = "AITalksNow"


def load_config(thumb_media_id: str | None = None) -> WeChatConfig:
    load_env_file()
    appid = os.environ.get("WECHAT_APPID", "").strip()
    appsecret = os.environ.get("WECHAT_APPSECRET", "").strip()
    thumb = (thumb_media_id or os.environ.get("WECHAT_THUMB_MEDIA_ID", "")).strip()
    thumb_path = os.environ.get("WECHAT_THUMB_MEDIA_PATH", "").strip()
    author = os.environ.get("WECHAT_AUTHOR", "AITalksNow").strip()
    missing = []
    if not appid:
        missing.append("WECHAT_APPID")
    if not appsecret:
        missing.append("WECHAT_APPSECRET")
    if missing:
        raise RuntimeError("Missing WeChat configuration: " + ", ".join(missing))
    return WeChatConfig(
        appid=appid,
        appsecret=appsecret,
        thumb_media_id=thumb,
        thumb_media_path=thumb_path,
        author=author,
    )


def get_access_token(config: WeChatConfig) -> str:
    params = parse.urlencode(
        {
            "grant_type": "client_credential",
            "appid": config.appid,
            "secret": config.appsecret,
        }
    )
    data = http_json(f"{TOKEN_URL}?{params}")
    if "access_token" not in data:
        raise RuntimeError(f"WeChat token error: {data}")
    return str(data["access_token"])


def upload_content_image(access_token: str, image_path: str | Path) -> str:
    url = f"{UPLOAD_IMAGE_URL}?{parse.urlencode({'access_token': access_token})}"
    response = http_multipart(url, {"media": Path(image_path)})
    if "url" not in response:
        raise RuntimeError(f"WeChat image upload error for {image_path}: {response}")
    return str(response["url"])


def upload_thumb_media(access_token: str, image_path: str | Path) -> str:
    url = f"{ADD_MATERIAL_URL}?{parse.urlencode({'access_token': access_token, 'type': 'image'})}"
    response = http_multipart(url, {"media": Path(image_path)})
    media_id = response.get("media_id")
    if not media_id:
        raise RuntimeError(f"WeChat thumb upload error for {image_path}: {response}")
    return str(media_id)


def add_draft(access_token: str, article: dict[str, Any]) -> dict[str, Any]:
    url = f"{ADD_DRAFT_URL}?{parse.urlencode({'access_token': access_token})}"
    payload = {"articles": [article]}
    response = http_json(url, method="POST", payload=payload)
    if "media_id" not in response:
        raise RuntimeError(f"WeChat add draft error: {response}")
    return response


def upload_draft(draft_path: str | Path, thumb_media_id: str | None = None) -> dict[str, Any]:
    draft = parse_draft(draft_path)
    config = load_config(thumb_media_id=thumb_media_id)
    if not config.thumb_media_id and not config.thumb_media_path:
        draft_thumb = default_thumb_path_for_draft(draft)
        if draft_thumb and draft_thumb.exists():
            config.thumb_media_path = str(draft_thumb)
    if not config.thumb_media_id and not config.thumb_media_path:
        raise RuntimeError(
            "Missing WeChat thumb: set WECHAT_THUMB_MEDIA_ID, WECHAT_THUMB_MEDIA_PATH, "
            "pass --thumb-media-id, or add assets/YYYY-MM-DD-slug/thumb.jpg"
        )
    access_token = get_access_token(config)
    if not config.thumb_media_id and config.thumb_media_path:
        config.thumb_media_id = upload_thumb_media(access_token, config.thumb_media_path)
    image_url_map = upload_draft_images(draft, access_token)
    content = render_article_content(draft, image_url_map=image_url_map)
    content = strip_leading_h1(content)
    if len(content) >= 20000 or len(content.encode("utf-8")) >= 1_000_000:
        raise RuntimeError(
            f"Rendered WeChat content is {len(content)} characters / "
            f"{len(content.encode('utf-8'))} bytes; the draft API requires "
            "less than 20,000 characters and less than 1MB. Shorten the article "
            "or split it before uploading."
        )
    article = build_article_payload(draft, config, content)
    return add_draft(access_token, article)


def upload_draft_images(draft: Draft, access_token: str) -> dict[str, str]:
    image_url_map: dict[str, str] = {}
    for _alt, src, _line_number in find_images(draft.body):
        local_path = resolve_image_path(draft, src)
        if not local_path:
            continue
        image_url_map[src] = upload_content_image(access_token, local_path)
        time.sleep(0.2)
    return image_url_map


def build_article_payload(draft: Draft, config: WeChatConfig, content: str) -> dict[str, Any]:
    source_url = draft.metadata.get("source_url") or draft.metadata.get("paper_url", "")
    return {
        "title": draft.title[:32],
        "author": (draft.metadata.get("wechat_author") or config.author)[:16],
        "digest": draft.digest[:120],
        "content": content,
        "content_source_url": source_url,
        "thumb_media_id": config.thumb_media_id,
        "need_open_comment": 0,
        "only_fans_can_comment": 0,
    }


def default_thumb_path_for_draft(draft: Draft) -> Path | None:
    draft_date = draft.metadata.get("date", "").strip()
    slug = draft.slug
    if not draft_date or not slug:
        return None
    return ROOT / "assets" / f"{draft_date}-{slug}" / "thumb.jpg"


def strip_leading_h1(content: str) -> str:
    return re.sub(r'^\s*<h1\b[^>]*>.*?</h1>\s*', "", content, count=1, flags=re.DOTALL)


def http_json(url: str, method: str = "GET", payload: dict[str, Any] | None = None) -> dict[str, Any]:
    body = None
    headers = {"User-Agent": "aitalksnow/0.2"}
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = request.Request(url, data=body, method=method, headers=headers)
    with request.urlopen(req, timeout=30) as response:
        raw = response.read().decode("utf-8")
    return json.loads(raw)


def http_multipart(url: str, files: dict[str, Path]) -> dict[str, Any]:
    boundary = f"----aitalksnow-{int(time.time() * 1000)}"
    chunks: list[bytes] = []
    for field_name, path in files.items():
        filename = path.name
        mime_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode("utf-8"),
                f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"),
                path.read_bytes(),
                b"\r\n",
            ]
        )
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(chunks)
    req = request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(body)),
            "User-Agent": "aitalksnow/0.2",
        },
    )
    with request.urlopen(req, timeout=60) as response:
        raw = response.read().decode("utf-8")
    return json.loads(raw)


def redact_secret(value: str) -> str:
    if len(value) <= 8:
        return "***"
    return f"{value[:4]}...{value[-4:]}"

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import json
import re
from typing import Any

from .env import ROOT


SKILLS_DIR = ROOT / ".dsh" / "skills"
LEGACY_SKILLS_DIR = ROOT / "skills"
DEFAULT_SKILL_ID = "paper-sharing"
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


class SkillError(RuntimeError):
    """Raised when a project skill manifest cannot be loaded."""


@dataclass(frozen=True)
class Skill:
    id: str
    path: Path
    manifest: dict[str, Any]

    @property
    def name(self) -> str:
        return str(self.manifest.get("name") or self.id)

    @property
    def channels(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("channels") or ("wechat",))

    @property
    def required_metadata(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("metadata", {}).get("required", []))

    @property
    def recommended_metadata(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("metadata", {}).get("recommended", []))

    @property
    def required_sections(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("sections", {}).get("required", []))

    @property
    def optional_sections(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("sections", {}).get("optional", []))

    @property
    def optional_section_parents(self) -> tuple[str, ...]:
        return tuple(self.manifest.get("sections", {}).get("optional_parents", []))

    @property
    def section_aliases(self) -> dict[str, tuple[str, ...]]:
        raw = self.manifest.get("sections", {}).get("aliases", {})
        return {str(key): tuple(str(alias) for alias in value) for key, value in raw.items()}

    def channel(self, channel: str) -> dict[str, Any]:
        config = self.manifest.get(channel, {})
        if not isinstance(config, dict):
            raise SkillError(f"Invalid channel config for {self.id}.{channel}")
        return config


def _skill_manifest_path(skill_id: str) -> Path | None:
    for root in (SKILLS_DIR, LEGACY_SKILLS_DIR):
        candidate = root / skill_id / "skill.json"
        if candidate.exists():
            return candidate
    return None


@lru_cache(maxsize=32)
def load_skill(skill_id: str = DEFAULT_SKILL_ID) -> Skill:
    if not SKILL_ID_RE.fullmatch(skill_id):
        raise SkillError(f"Invalid skill id: {skill_id}")
    manifest_path = _skill_manifest_path(skill_id)
    if manifest_path is None:
        raise SkillError(
            f"Skill manifest not found: {skill_id}. Expected {SKILLS_DIR / skill_id / 'skill.json'}"
        )
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SkillError(f"Cannot read skill manifest {manifest_path}: {exc}") from exc
    if not isinstance(manifest, dict):
        raise SkillError(f"Skill manifest must be a JSON object: {manifest_path}")
    manifest_id = manifest.get("id")
    if manifest_id and manifest_id != skill_id:
        raise SkillError(f"Skill id mismatch in {manifest_path}: {manifest_id} != {skill_id}")
    return Skill(id=skill_id, path=manifest_path, manifest=manifest)


def list_skills() -> list[Skill]:
    skills: list[Skill] = []
    seen: set[str] = set()
    for root in (SKILLS_DIR, LEGACY_SKILLS_DIR):
        if not root.exists():
            continue
        for child in sorted(root.iterdir()):
            if not child.is_dir() or child.name in seen or not SKILL_ID_RE.fullmatch(child.name):
                continue
            if not (child / "skill.json").exists():
                continue
            try:
                skills.append(load_skill(child.name))
            except SkillError:
                continue
            seen.add(child.name)
    return skills


def _frontmatter_value(text: str, key: str) -> str | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        name, _, value = line.partition(":")
        if name.strip() == key:
            value = value.strip().strip("\"'")
            return value or None
    return None


def skill_id_for_path(path: str | Path) -> str:
    """Read the declared skill from front matter or JSON, else use the default."""
    target = Path(path)
    try:
        text = target.read_text(encoding="utf-8")
    except OSError:
        return DEFAULT_SKILL_ID
    if target.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return DEFAULT_SKILL_ID
        if isinstance(data, dict):
            value = data.get("skill")
            if isinstance(value, str) and SKILL_ID_RE.fullmatch(value):
                return value
        return DEFAULT_SKILL_ID
    declared = _frontmatter_value(text, "skill")
    if declared and SKILL_ID_RE.fullmatch(declared):
        return declared
    return DEFAULT_SKILL_ID


def resolve_skill(path: str | Path, skill_id: str | None = None) -> Skill:
    return load_skill(skill_id or skill_id_for_path(path))


def detect_channel(path: str | Path, skill: Skill, channel: str | None = None) -> str:
    if channel:
        if channel not in skill.channels:
            raise SkillError(f"Channel {channel} is not enabled for skill {skill.id}")
        return channel
    name = Path(path).name
    for candidate in skill.channels:
        suffix = str(skill.channel(candidate).get("file_suffix", ""))
        if suffix and name.endswith(suffix):
            return candidate
    return "wechat" if "wechat" in skill.channels else skill.channels[0]

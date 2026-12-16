from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
import unicodedata

from .skills import Skill, detect_channel, resolve_skill


VALID_STATUSES = {"draft", "review", "approved", "uploaded", "published"}
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
CHINESE_NUMBER_PREFIX = r"(?:[一二三四五六七八九十百千]+、)?\s*"
TABLE_SEPARATOR_RE = re.compile(
    r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$"
)


@dataclass
class Draft:
    metadata: dict[str, str]
    body: str
    path: Path | None = None

    @property
    def title(self) -> str:
        return self.metadata.get("title") or self.metadata.get("paper_title") or "Untitled"

    @property
    def slug(self) -> str:
        return self.metadata.get("slug") or slugify(self.title)

    @property
    def digest(self) -> str:
        digest = self.metadata.get("digest", "").strip()
        if digest:
            return digest[:120]
        for line in self.body.splitlines():
            text = line.strip()
            if text and not text.startswith("#") and not IMAGE_RE.search(text):
                return strip_markdown(text)[:120]
        return self.title[:120]


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    line: int


def parse_draft(path: str | Path) -> Draft:
    draft_path = Path(path)
    text = draft_path.read_text(encoding="utf-8")
    metadata, body = parse_frontmatter(text)
    return Draft(metadata=metadata, body=body.strip() + "\n", path=draft_path)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text

    raw_metadata = match.group(1)
    metadata: dict[str, str] = {}
    for raw_line in raw_metadata.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        metadata[key.strip()] = value.strip().strip("\"'")
    return metadata, text[match.end() :]


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_value).strip("-").lower()
    return slug or "paper"


def strip_markdown(value: str) -> str:
    value = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"[*_`>#-]+", "", value)
    return re.sub(r"\s+", " ", value).strip()


def find_images(body: str) -> list[tuple[str, str, int]]:
    images: list[tuple[str, str, int]] = []
    for line_number, line in enumerate(body.splitlines(), start=1):
        for match in IMAGE_RE.finditer(line):
            images.append((match.group(1).strip(), match.group(2).strip(), line_number))
    return images


def find_markdown_tables(body: str) -> list[int]:
    """Return 1-based line numbers of Markdown table separator rows."""
    lines = body.splitlines()
    in_fence = False
    fence_marker = ""
    tables: list[int] = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        fence_match = FENCE_RE.match(stripped)
        if fence_match:
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue
        if in_fence or index == 0:
            continue
        if TABLE_SEPARATOR_RE.match(line) and "|" in lines[index - 1]:
            tables.append(index + 1)
    return tables


def resolve_image_path(draft: Draft, image_src: str) -> Path | None:
    if re.match(r"^[a-z]+://", image_src):
        return None
    if image_src.startswith("#"):
        return None
    path = Path(image_src)
    if path.is_absolute():
        return path
    if draft.path:
        return (draft.path.parent / path).resolve()
    return path.resolve()


def iter_headings(body: str) -> list[Heading]:
    headings: list[Heading] = []
    in_fence = False
    fence_marker = ""
    for index, line in enumerate(body.splitlines()):
        stripped = line.strip()
        if FENCE_RE.match(stripped):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line.rstrip())
        if match:
            headings.append(Heading(level=len(match.group(1)), title=match.group(2).strip(), line=index))
    return headings


def section_titles(skill: Skill, canonical: str) -> tuple[str, ...]:
    return (canonical, *skill.section_aliases.get(canonical, ()))


def heading_matches_section(title: str, skill: Skill, canonical: str) -> bool:
    for alias in section_titles(skill, canonical):
        pattern = rf"^{CHINESE_NUMBER_PREFIX}{re.escape(alias)}$"
        if re.fullmatch(pattern, title):
            return True
    return False


def canonical_section(title: str, skill: Skill) -> str | None:
    for canonical in (*skill.required_sections, *skill.optional_sections):
        if heading_matches_section(title, skill, canonical):
            return canonical
    return None


def _nearest_parent_h2(heading: Heading, headings: list[Heading]) -> Heading | None:
    for candidate in reversed(headings):
        if candidate.line >= heading.line:
            continue
        if candidate.level == 2:
            return candidate
    return None


def _has_subsection(section_heading: Heading, headings: list[Heading]) -> bool:
    following_h2 = [h for h in headings if h.level == 2 and h.line > section_heading.line]
    end_line = min((h.line for h in following_h2), default=10**12)
    return any(
        heading.level == 3 and section_heading.line < heading.line < end_line
        for heading in headings
    )


def validate_draft(
    path: str | Path,
    skill_id: str | None = None,
    channel: str | None = None,
) -> list[str]:
    draft = parse_draft(path)
    skill = resolve_skill(path, skill_id)
    channel = detect_channel(path, skill, channel)
    channel_config = skill.channel(channel)
    errors: list[str] = []

    if not draft.metadata:
        errors.append("Missing front matter: expected YAML-style metadata at the top of the draft")

    for key in skill.required_metadata:
        if not draft.metadata.get(key):
            errors.append(f"Missing metadata: {key}")

    status = draft.metadata.get("status", "")
    if status and status not in VALID_STATUSES:
        errors.append(f"Invalid status: {status}. Expected one of {sorted(VALID_STATUSES)}")

    headings = iter_headings(draft.body)
    section_headings: dict[str, Heading] = {}

    for canonical in skill.required_sections:
        found = next(
            (
                heading
                for heading in headings
                if heading.level == 2 and heading_matches_section(heading.title, skill, canonical)
            ),
            None,
        )
        if found is None:
            errors.append(f"Missing required section: ## {canonical}")
        else:
            section_headings[canonical] = found

    optional_parents = set(skill.optional_section_parents)
    for heading in headings:
        canonical = canonical_section(heading.title, skill)
        if canonical not in skill.optional_sections:
            continue
        if heading.level != 3:
            parents = " or ".join(skill.optional_section_parents) or "a required section"
            errors.append(
                f"Optional section {canonical} must be an H3 subsection under {parents}"
            )
            continue
        parent = _nearest_parent_h2(heading, headings)
        parent_name = canonical_section(parent.title, skill) if parent else None
        if parent_name not in optional_parents:
            parents = " or ".join(skill.optional_section_parents) or "a required section"
            errors.append(f"Optional section {canonical} must be an H3 subsection under {parents}")

    if channel_config.get("require_subsections"):
        for canonical, heading in section_headings.items():
            if not _has_subsection(heading, headings):
                errors.append(
                    f"Section ## {canonical} needs at least one H3 subsection for {channel}"
                )

    if channel == "wechat" and channel_config.get("require_images", False):
        images = find_images(draft.body)
        if not images:
            errors.append("Missing images: add at least one source screenshot or figure image")
        for alt, src, line_number in images:
            if not alt:
                errors.append(f"Image on line {line_number} is missing alt text")
            local_path = resolve_image_path(draft, src)
            if local_path and not local_path.exists():
                errors.append(f"Image file does not exist: {local_path}")

    if channel == "wechat" and not channel_config.get("allow_markdown_tables", True):
        tables = find_markdown_tables(draft.body)
        if tables:
            lines = ", ".join(str(line) for line in tables)
            errors.append(
                f"Markdown tables are not allowed for {skill.id}; "
                f"render structured data as an image (table separator on line {lines})"
            )

    return errors


def chinese_number(value: int) -> str:
    digits = "零一二三四五六七八九"
    if value < 10:
        return digits[value]
    if value < 20:
        return "十" + (digits[value - 10] if value > 10 else "")
    if value < 100:
        tens, ones = divmod(value, 10)
        return digits[tens] + "十" + (digits[ones] if ones else "")
    return str(value)


def _section_heading(index: int, title: str) -> str:
    return f"## {chinese_number(index)}、{title}"


def build_new_draft(
    title: str,
    paper_url: str = "",
    venue: str = "",
    authors: str = "",
    slug: str | None = None,
    draft_date: str | None = None,
    wechat_author: str = "AITalksNow",
    skill_id: str = "paper-sharing",
    *,
    source_url: str = "",
    product_name: str = "",
    organization: str = "",
    extra_metadata: dict[str, str] | None = None,
) -> tuple[str, str]:
    draft_date = draft_date or date.today().isoformat()
    slug = slug or slugify(title)
    skill = resolve_skill(Path("draft.md"), skill_id)

    source_url = source_url or paper_url
    normalized_extra = {
        str(key).strip(): str(value).strip()
        for key, value in (extra_metadata or {}).items()
        if str(key).strip()
    }
    values = {
        "status": "review",
        "skill": skill.id,
        "title": title,
        "paper_title": title,
        "paper_url": source_url,
        "venue": venue,
        "authors": authors,
        "product_name": product_name,
        "source_url": source_url,
        "organization": organization,
        "date": draft_date,
        "slug": slug,
        "wechat_author": wechat_author,
        "digest": "",
    }
    values.update(normalized_extra)

    missing = [key for key in skill.required_metadata if not values.get(key)]
    if missing:
        raise ValueError(
            f"Missing metadata for {skill.id}: {', '.join(missing)}. "
            "Pass the matching new-draft options or add them with --meta KEY=VALUE."
        )

    metadata_keys = list(skill.required_metadata) + list(skill.recommended_metadata)
    if "skill" not in metadata_keys:
        metadata_keys.insert(0, "skill")
    metadata_keys.extend(key for key in normalized_extra if key not in metadata_keys)
    seen: set[str] = set()
    metadata_lines: list[str] = []
    for key in metadata_keys:
        if key in seen or key not in values:
            continue
        seen.add(key)
        metadata_lines.append(f"{key}: {values[key]}".rstrip())

    filename = f"{draft_date}-{slug}.md"
    section_blocks = []
    for index, section in enumerate(skill.required_sections, start=1):
        body = "TODO"
        if skill.id == "paper-sharing" and section == "研究方法":
            body = f"""TODO

![图1：原论文核心图](../assets/{draft_date}-{slug}/figure-1.png)
"""
        section_blocks.append(f"{_section_heading(index, section)}\n\n### {index}.1 TODO\n\n{body}\n")
    content = f"""---
{chr(10).join(metadata_lines)}
---

# {title}

TODO

{chr(10).join(section_blocks)}
"""
    return filename, content

from __future__ import annotations

from html import escape
from pathlib import Path
import re

from .drafts import Draft, IMAGE_RE, parse_draft


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEMPLATE = ROOT / "templates" / "wechat_article.html"


def render_file(
    draft_path: str | Path,
    output_path: str | Path | None = None,
    image_url_map: dict[str, str] | None = None,
) -> Path:
    draft = parse_draft(draft_path)
    output = Path(output_path) if output_path else ROOT / "output" / f"{draft.metadata.get('date', 'draft')}-{draft.slug}.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    html = render_document(draft, image_url_map=image_url_map)
    output.write_text(html, encoding="utf-8")
    return output


def render_document(draft: Draft, image_url_map: dict[str, str] | None = None) -> str:
    template = DEFAULT_TEMPLATE.read_text(encoding="utf-8")
    content = render_article_content(draft, image_url_map=image_url_map)
    return template.replace("{{ title }}", escape(draft.title)).replace("{{ content }}", indent(content, "    "))


def render_article_content(draft: Draft, image_url_map: dict[str, str] | None = None) -> str:
    image_url_map = image_url_map or {}
    lines = draft.body.splitlines()
    html_parts: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    blockquote: list[str] = []
    table_rows: list[str] = []

    def flush_paragraph() -> None:
        if paragraph:
            text = " ".join(item.strip() for item in paragraph)
            html_parts.append(f'<p style="{P_STYLE}">{inline_markdown(text)}</p>')
            paragraph.clear()

    def flush_list() -> None:
        if list_items:
            items = "".join(f'<li style="{LI_STYLE}">{item}</li>' for item in list_items)
            html_parts.append(f'<ul style="{UL_STYLE}">{items}</ul>')
            list_items.clear()

    def flush_blockquote() -> None:
        if blockquote:
            citation = parse_citation_lines(blockquote)
            if citation:
                html_parts.append(render_citation(citation))
            else:
                text = "<br>".join(inline_markdown(line) for line in blockquote)
                html_parts.append(f'<blockquote style="{QUOTE_STYLE}">{text}</blockquote>')
            blockquote.clear()

    def flush_table() -> None:
        if not table_rows:
            return
        if len(table_rows) >= 2 and is_table_separator(table_rows[1]):
            html_parts.append(render_table(table_rows))
        else:
            for row in table_rows:
                html_parts.append(f'<p style="{P_STYLE}">{inline_markdown(row)}</p>')
        table_rows.clear()

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()

        if not stripped:
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            continue

        if is_source_note(stripped):
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            html_parts.append(f'<p style="{SOURCE_NOTE_STYLE}">{inline_markdown(stripped)}</p>')
            continue

        if is_caption_line(stripped):
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            html_parts.append(render_caption_line(stripped))
            continue

        if is_table_row(stripped):
            flush_paragraph()
            flush_list()
            flush_blockquote()
            table_rows.append(stripped)
            continue

        image_match = IMAGE_RE.fullmatch(stripped)
        if image_match:
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            alt, src = image_match.group(1).strip(), image_match.group(2).strip()
            html_parts.append(render_image(alt, image_url_map.get(src, src)))
            continue

        if stripped.startswith("#"):
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            level = len(stripped) - len(stripped.lstrip("#"))
            title = stripped[level:].strip()
            html_parts.append(render_heading(level, title))
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            flush_list()
            flush_table()
            blockquote.append(stripped.lstrip("> "))
            continue

        if re.match(r"^[-*]\s+", stripped):
            flush_paragraph()
            flush_blockquote()
            flush_table()
            list_items.append(inline_markdown(re.sub(r"^[-*]\s+", "", stripped)))
            continue

        paragraph.append(stripped)

    flush_paragraph()
    flush_list()
    flush_blockquote()
    flush_table()
    return "\n".join(html_parts)


def render_heading(level: int, title: str) -> str:
    text = inline_markdown(title)
    if level == 1:
        return f'<h1 style="{H1_STYLE}">{text}</h1>'
    if level == 2:
        return f'<h2 style="{H2_STYLE}">{text}</h2>'
    return f'<h3 style="{H3_STYLE}">{text}</h3>'


def render_image(alt: str, src: str) -> str:
    caption, style = parse_image_alt(alt)
    safe_src = escape(src, quote=True)
    safe_alt = escape(caption, quote=True)
    if caption.startswith("原论文 Table"):
        return (
            f'<figure style="{FIGURE_STYLE}">'
            f'<section style="{WIDE_IMAGE_SCROLL_STYLE}">'
            f'<img src="{safe_src}" alt="{safe_alt}" style="{WIDE_TABLE_IMAGE_STYLE}">'
            f'</section>'
            "</figure>"
            f'<p style="{TABLE_HINT_STYLE}">左右滑动查看完整表格</p>'
        )
    return (
        f'<figure style="{FIGURE_STYLE}">'
        f'<img src="{safe_src}" alt="{safe_alt}" style="{style}">'
        f'<figcaption style="{CAPTION_STYLE}">{safe_alt}</figcaption>'
        "</figure>"
    )


def parse_image_alt(alt: str) -> tuple[str, str]:
    match = re.match(r"^(.*?)\s*\{width=(\d{1,3})%\}\s*$", alt)
    if not match:
        return alt, IMG_STYLE

    caption = match.group(1).strip() or alt
    width = max(1, min(100, int(match.group(2))))
    style = IMG_STYLE.replace("max-width: 100%;", f"max-width: {width}%;")
    return caption, style


def inline_markdown(text: str) -> str:
    escaped = escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code style=\"background:#f5f7fa;padding:1px 4px;border-radius:4px;\">\1</code>", escaped)
    escaped = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", link_repl, escaped)
    if re.fullmatch(r"\*[^*]+\*", escaped):
        escaped = f'<span style="{SOURCE_STYLE}">{escaped.strip("*")}</span>'
    return escaped


def parse_citation_lines(lines: list[str]) -> list[tuple[str, str]] | None:
    parsed: list[tuple[str, str]] = []
    for line in lines:
        match = re.fullmatch(r"\*\*(标题|作者|机构|出处)\*\*：(.*)", line.strip())
        if not match:
            return None
        parsed.append((match.group(1), match.group(2).strip()))
    return parsed or None


def render_citation(items: list[tuple[str, str]]) -> str:
    rows = "".join(
        f'<tr><td style="{CITATION_LABEL_STYLE}">{label}：</td>'
        f'<td style="{CITATION_VALUE_STYLE}">{inline_markdown(value)}</td></tr>'
        for label, value in items
    )
    return (
        f'<section style="{CITATION_BLOCK_STYLE}">'
        f'<table style="{CITATION_TABLE_STYLE}">'
        f"<tbody>{rows}</tbody>"
        "</table>"
        "</section>"
    )


def is_source_note(text: str) -> bool:
    return bool(re.fullmatch(r"\*(来源|Source)：.+\*", text))


def is_table_row(text: str) -> bool:
    return text.count("|") >= 2 and text.strip().startswith("|") and text.strip().endswith("|")


def is_table_separator(text: str) -> bool:
    stripped = text.strip().strip("|")
    return bool(stripped) and all(part.strip(": -") == "" for part in stripped.split("|"))


def split_table_row(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def render_table(rows: list[str]) -> str:
    header = split_table_row(rows[0])
    body = [normalize_table_row(split_table_row(row), len(header)) for row in rows[2:]]
    return render_compact_table(header, body)


def table_column_widths(column_count: int) -> list[int]:
    if column_count <= 1:
        return [100]
    if column_count == 2:
        return [50, 50]
    if column_count == 3:
        return [40, 30, 30]
    if column_count == 4:
        return [34, 22, 22, 22]
    rest = round((100 - 28) / (column_count - 1), 2)
    return [28] + [rest] * (column_count - 1)


def render_compact_table(header: list[str], body: list[list[str]]) -> str:
    thead = "".join(f'<th style="{TH_STYLE}">{inline_markdown(cell)}</th>' for cell in header)
    tbody_rows = []
    for row in body:
        if len(row) == len(header) and row[0] and all(not cell for cell in row[1:]):
            tbody_rows.append(
                f'<tr><td colspan="{len(header)}" style="{TABLE_SECTION_STYLE}">{inline_markdown(row[0])}</td></tr>'
            )
            continue
        cells = "".join(f'<td style="{TD_STYLE}">{inline_markdown(cell)}</td>' for cell in row)
        tbody_rows.append(f"<tr>{cells}</tr>")
    colgroup = "".join(f'<col style="width:{width}%;">' for width in table_column_widths(len(header)))
    min_width = max(320, 160 * len(header))
    html = (
        f'<section style="{TABLE_BLOCK_STYLE}">'
        f'<table style="{TABLE_STYLE}min-width:{min_width}px;">'
        f"<colgroup>{colgroup}</colgroup>"
        f"<thead><tr>{thead}</tr></thead>"
        f"<tbody>{''.join(tbody_rows)}</tbody>"
        "</table>"
        "</section>"
    )
    if len(header) >= 3:
        html += f'<p style="{TABLE_HINT_STYLE}">左右滑动查看完整表格</p>'
    return html


def normalize_table_row(cells: list[str], header_len: int) -> list[str]:
    normalized = list(cells)
    while len(normalized) > header_len and normalized[-1] == "":
        normalized.pop()
    if len(normalized) < header_len:
        normalized.extend([""] * (header_len - len(normalized)))
    return normalized


def is_caption_line(text: str) -> bool:
    return bool(re.fullmatch(r"(图|表)\s*\d+[：:].+", text))


def render_caption_line(text: str) -> str:
    return f'<p style="{CAPTION_STYLE}">{inline_markdown(text)}</p>'


def link_repl(match: re.Match[str]) -> str:
    label = match.group(1)
    url = match.group(2)
    return f'<a href="{url}" style="color:#2563eb;text-decoration:none;">{label}</a>'


def indent(text: str, prefix: str) -> str:
    return "\n".join(prefix + line if line else line for line in text.splitlines())


P_STYLE = "margin:12px 0;font-size:15px;line-height:1.85;"
H1_STYLE = "font-size:24px;line-height:1.35;margin:0 0 18px;"
H2_STYLE = "font-size:19px;line-height:1.45;margin:28px 0 12px;padding-left:10px;border-left:4px solid #2563eb;"
H3_STYLE = "font-size:16px;line-height:1.5;margin:20px 0 10px;"
QUOTE_STYLE = "margin:16px 0;padding:10px 14px;border-left:3px solid #94a3b8;background:#f8fafc;color:#475569;font-size:14px;line-height:1.75;text-align:left;"
CITATION_BLOCK_STYLE = "margin:16px 0;padding:10px 14px;border-left:3px solid #94a3b8;background:#f8fafc;"
CITATION_TABLE_STYLE = "width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px;line-height:1.7;color:#475569;"
CITATION_LABEL_STYLE = "width:16%;padding:2px 8px 2px 0;vertical-align:top;font-weight:700;white-space:nowrap;"
CITATION_VALUE_STYLE = "padding:2px 0;vertical-align:top;"
FIGURE_STYLE = "margin:18px 0;text-align:center;"
IMG_STYLE = "max-width:100%;height:auto;border-radius:6px;border:1px solid #e5e7eb;"
WIDE_IMAGE_SCROLL_STYLE = "margin:0;width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;"
WIDE_TABLE_IMAGE_STYLE = "width:900px;max-width:none;height:auto;border-radius:6px;border:1px solid #e5e7eb;"
CAPTION_STYLE = "margin-top:6px;color:#667085;font-size:13px;line-height:1.55;text-align:center;"
SOURCE_STYLE = "color:#667085;font-size:13px;"
SOURCE_NOTE_STYLE = "margin:-8px 0 18px;color:#667085;font-size:13px;line-height:1.55;text-align:center;"
TABLE_BLOCK_STYLE = "margin:16px 0 20px;width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;"
TABLE_STYLE = "width:100%;table-layout:fixed;border-collapse:collapse;font-size:12px;line-height:1.5;color:#263238;background:#fff;"
TABLE_HINT_STYLE = "margin:-12px 0 18px;font-size:12px;color:#667085;"
TH_STYLE = "padding:5px 4px;border:1px solid #e5e7eb;background:#f8fafc;text-align:left;"
TD_STYLE = "padding:5px 4px;border:1px solid #e5e7eb;vertical-align:top;"
TABLE_SECTION_STYLE = "padding:8px 10px;border:1px solid #e5e7eb;text-align:center;font-style:italic;background:#fafafa;"
UL_STYLE = "padding-left:1.2em;margin:12px 0 18px;color:#263238;"
LI_STYLE = "margin:6px 0;font-size:15px;line-height:1.85;color:#263238;"

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .drafts import build_new_draft, validate_draft
from .env import ROOT
from .images import extract_pdf_images
from .renderer import render_file
from .skills import SkillError, list_skills
from .wechat import upload_draft


def _parse_meta(items: list[str]) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for item in items:
        key, separator, value = item.partition("=")
        if not separator or not key.strip():
            raise ValueError(f"Invalid --meta value {item!r}: expected KEY=VALUE")
        metadata[key.strip()] = value.strip()
    return metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aitalksnow",
        description="AITalksNow WeChat content tools with scene-specific skills.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new-draft", help="Create a new draft skeleton.")
    new_parser.add_argument("--title", required=True)
    new_parser.add_argument("--skill", default="paper-sharing")
    new_parser.add_argument("--source-url", default="", help="Official source URL; used as paper_url for paper-sharing.")
    new_parser.add_argument("--paper-url", default="", help="Paper URL; accepted as an alias for --source-url.")
    new_parser.add_argument("--venue", default="arXiv")
    new_parser.add_argument("--authors", default="Unknown")
    new_parser.add_argument("--product-name", default="")
    new_parser.add_argument("--organization", default="")
    new_parser.add_argument(
        "--meta",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Extra front-matter metadata; repeat for multiple keys.",
    )
    new_parser.add_argument("--slug")
    new_parser.add_argument("--date")
    new_parser.add_argument("--wechat-author", default="AITalksNow")
    new_parser.add_argument("--out-dir", default=str(ROOT / "drafts"))

    subparsers.add_parser("list-skills", help="List available content skills and their required sections.")

    validate_parser = subparsers.add_parser("validate", help="Validate a WeChat Markdown draft.")
    validate_parser.add_argument("draft")
    validate_parser.add_argument("--skill", default=None)

    render_parser = subparsers.add_parser("render", help="Render a WeChat draft to WeChat-friendly HTML.")
    render_parser.add_argument("draft")
    render_parser.add_argument("--out")
    render_parser.add_argument("--skill", default=None)

    upload_parser = subparsers.add_parser("upload", help="Upload a reviewed WeChat draft to the WeChat draft box.")
    upload_parser.add_argument("draft")
    upload_parser.add_argument("--thumb-media-id")

    image_parser = subparsers.add_parser("extract-images", help="Extract embedded images from a PDF.")
    image_parser.add_argument("pdf")
    image_parser.add_argument("--out-dir", required=True)
    image_parser.add_argument("--max-images", type=int, default=8)

    args = parser.parse_args(argv)

    try:
        if args.command == "new-draft":
            filename, content = build_new_draft(
                title=args.title,
                paper_url=args.paper_url,
                venue=args.venue,
                authors=args.authors,
                slug=args.slug,
                draft_date=args.date,
                wechat_author=args.wechat_author,
                skill_id=args.skill,
                source_url=args.source_url,
                product_name=args.product_name,
                organization=args.organization,
                extra_metadata=_parse_meta(args.meta),
            )
            out_dir = Path(args.out_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / filename
            if out_path.exists():
                parser.error(f"Draft already exists: {out_path}")
            out_path.write_text(content, encoding="utf-8")
            print(out_path)
            return 0

        if args.command == "list-skills":
            for skill in list_skills():
                sections = " / ".join(skill.required_sections)
                print(f"{skill.id}\t{skill.name}\t{sections}")
            return 0

        if args.command == "validate":
            errors = validate_draft(args.draft, skill_id=args.skill)
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
            print("OK")
            return 0

        if args.command == "render":
            out_path = render_file(args.draft, output_path=args.out)
            print(out_path)
            return 0

        if args.command == "upload":
            response = upload_draft(args.draft, thumb_media_id=args.thumb_media_id)
            print(response)
            return 0

        if args.command == "extract-images":
            images = extract_pdf_images(args.pdf, args.out_dir, max_images=args.max_images)
            for image in images:
                print(image)
            return 0

    except (SkillError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

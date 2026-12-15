# Changelog

All notable changes to AITalksNow are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Project versions use semantic versioning with `x.y.z`: `x` for a release, `y` for a new requirement or feature, and `z` for a bug fix.

## [1.3.0] - 2026-12-15

### Changed

- SOP review after the accepted ACE article: added the operational distinction between drafts and published articles. Uploading creates a new draft and never replaces an already published article; updating published content requires republishing or replacing it from the latest draft.
- Added draft-box cleanup guidance: remove same-title old drafts after each upload and keep only the latest draft, so reviewers do not open an outdated version.
- `paper-sharing` Skill updated to v17; README and daily prompt updated. No article content changes.

## [1.2.1] - 2026-12-15

### Changed

- Table screenshots now use the same figure numbering sequence as other images: Fig. 1–3 are paper figures, Fig. 4–6 are the AppWorld/Finance/Cost tables. In-text references were updated from Table 1/2/4 to Fig. 4/5/6.
- Table image captions now contain only the figure number and content, not "原论文 Table N"; the original paper table captions remain visible inside the screenshots.
- `paper-sharing` Skill updated to v16; README and daily prompt updated.

## [1.2.0] - 2026-12-15

### Changed

- Image captions no longer include a "来源" line. Figure and table captions only state the figure/table number and content. The image source-note feature and its validation requirement were removed.
- Original paper table screenshots are now displayed as ordinary images that can be tapped to zoom; they are no longer placed in horizontal scroll containers or given slide hints. Horizontal scrolling remains only for the Markdown-table fallback.
- `paper-sharing` Skill updated to v15; README and daily prompt updated to match.

## [1.1.0] - 2026-12-15

### Changed

- The article identity area now uses a crop of the original paper's first page (title, authors, institutions, and ICLR header) instead of a rebuilt text/citation table. The crop excludes email addresses, personal links, footnotes, and the abstract.
- Original paper tables are now preferred over rebuilt HTML tables. The ACE article replaces its two hand-built tables with the original Table 1 (AppWorld) and Table 2 (Finance), and adds the original Table 4 (cost and speed). Original table screenshots are displayed at a readable width inside a horizontal scroll container with a slide hint.
- `paper-sharing` Skill updated to v14: title-page identity crops and original table crops are the primary workflow; two-column citation tables and horizontal-scroll Markdown tables remain as fallbacks when the original cannot be captured.
- README, daily prompt, and tests documentation now describe the original-crop workflow.

### Added

- High-resolution original-paper crops for the ACE article: title/authors/institutions, Table 1, Table 2, and Table 4.

### Fixed

- Image and table source notes are now rendered under their figures. Previously the Markdown source notes were parsed away and never appeared in the HTML or the WeChat draft.
- Source notes were shortened to figure/table number plus venue and no longer include long, non-clickable URLs.

## [1.0.1] - 2026-12-15

### Fixed

- WeChat mobile tables no longer shrink into unreadable columns or get their right edge clipped. Every Markdown table is now placed in a horizontal scroll container with a readable minimum width, and the renderer adds a "左右滑动查看完整表格" hint below tables with three or more columns.
- Citation blocks no longer put a colon at the beginning of a wrapped line or add an extra line between a label and its value. The renderer now converts the citation block into a compact two-column metadata table: labels and colons in the left column, values in the right column.
- The citation block no longer includes a link row, because external links in the article body are not reliably openable inside WeChat. `paper_url` remains in front matter and is used as the WeChat "阅读原文" link.
- Citation authors and institutions are trimmed to the first three entries plus `et al.` when there are more than three, keeping the block compact on mobile.

### Changed

- `paper-sharing` Skill manifest updated to v13.
- README, daily prompt, and tests updated for the horizontal-scroll table design and the new citation format.
- Table font size increased to 12px and table cells use more comfortable padding; table columns now scale for tables with more than four columns instead of falling back to stacked cards.

## [1.0.0] - 2026-12-15

The first public release of AITalksNow. This release focuses on a single channel: WeChat Official Account paper-sharing articles and draft-box uploads.

### Added

- End-to-end WeChat paper-sharing workflow: fact base, five-section long-form draft, validation, HTML rendering, mobile-table checks, humanizer review, and draft-box upload.
- `paper-sharing` Skill v12 with a WeChat-only workflow and a machine-readable `skill.json`.
- CLI commands: `new-draft`, `validate`, `render`, `upload`, and `extract-images`.
- Mobile-friendly WeChat HTML renderer: compact tables stay full-width, and wide tables automatically fall back to stacked cards without horizontal scrolling.
- WeChat draft uploader: uploads the cover image and inline images, replaces image URLs, creates a draft, and never mass-sends or publishes automatically.
- Clear guidance for obtaining `WECHAT_APPID` / `WECHAT_APPSECRET`, configuring the API IP whitelist, and checking draft-box permissions.
- Unit tests covering Skill loading, five-section validation, limitation placement, HTML rendering, table fallback, draft payload limits, default cover resolution, and the legacy package name.

### Changed

- Project version is now `1.0.0`.
- The project is WeChat-only. The previous multi-channel structure was removed.
- Default article author in code, examples, and documentation is now the neutral value `AITalksNow`; set `WECHAT_AUTHOR` in `.env` to use a personal pen name.
- Inline HTML styles were compacted so the long-form ACE article fits under the WeChat draft API limit of 20,000 characters while preserving its layout.
- README and changelog were rewritten for public release, including installation, configuration, architecture, testing, and privacy guidance.
- License copyright holder is now `AITalksNow Contributors`.

### Fixed

- Draft upload now resolves the default `assets/YYYY-MM-DD-slug/thumb.jpg` cover before validating the cover configuration.
- WeChat payload limits now follow the draft API: title 32 characters, author 16 characters, digest 120 characters, content under 20,000 characters and 1 MB.
- Added a pre-upload guard that rejects rendered content exceeding the draft API limits.
- Corrected mobile table overflow and preserved table readability after style compaction.
- Added the complete citation block under the article title and clarified the official proceedings link in the ACE article.

### Removed

- Xiaohongshu publication copy, card scripts, PNG cards, card renderers, Seedream visual generation, visual variation pipeline, and their tests.
- `validate-cards`, `generate-visuals`, and `render-cards` CLI commands and the `xiaohongshu` channel configuration.
- Seedream/ARK configuration from `.env.example` and project documentation.

### Security

- `.env`, `.env.*`, private keys, certificates, and local credential files are ignored by Git.
- Local drafts, paper figures, rendered HTML, wallpapers, source PDFs, and generated images remain outside version control.
- Personal default handles were removed from tracked source and documentation.

## Earlier development

Versions before 1.0.0 were internal development snapshots and were not separately released. The 0.2.0 line explored a multi-channel workflow; 1.0.0 replaces it with the WeChat-only release documented above.

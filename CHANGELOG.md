# Changelog

All notable changes to AITalksNow are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Project versions use semantic versioning with `x.y.z`: `x` for a release, `y` for a new requirement or feature, and `z` for a bug fix.

## [1.7.2] - 2026-12-16

### Changed

- `product-sharing` Skill 更新到 v3：套餐、额度等普通数值改用列表或完整句子，不单独制作整张信息图；信息图只保留给界面状态、操作关系或机制联系。
- Skydive 稿件删除图4，把套餐时长改为五条列表，正文恢复为三张官方截图。
- 产品稿继续禁止 Markdown 表格，校验器保留表格检查。

### Fixed

- 恢复产品稿中普通数值信息的文本表达，避免用图片替代本可直接阅读的列表。

## [1.7.1] - 2026-12-16

### Changed

- `product-sharing` Skill 更新到 v2：套餐、额度等结构化数值优先做成图片，产品稿正文不再使用 Markdown 表格，避免手机端挤压或横向滑动。
- Skydive 稿件把套餐时长表替换为图4，正文引用、图注和图片素材同步更新。
- 校验器对声明禁止 Markdown 表格的 Skill 增加检查，产品稿出现表格时会报错。

### Fixed

- 补充产品稿 Markdown 表格校验测试。

## [1.7.0] - 2026-12-16

### Added

- 新增 `product-sharing` 产品解读 Skill，适用于官方产品发布和功能更新。它使用与论文分享不同的五段结构：产品背景、核心机制、使用方式、性能与安全、边界与开放。
- 新增 `list-skills` 命令，可直接查看可用场景及其必需章节。
- 项目支持按场景选择 Skill：`new-draft` 根据所选 Skill 生成 front matter 和章节骨架，并通过 `--meta KEY=VALUE` 接收扩展元数据。
- 新增 Skydive 产品解读稿件的源图、封面、公众号预览和事实核对后的正文。

### Changed

- `new-draft` 不再硬编码论文元数据。`paper-sharing` 继续使用论文字段，`product-sharing` 使用 `product_name`、`source_url`、`organization`、`announced_at` 和 `platform`。
- 上传草稿箱时，阅读原文优先读取 `source_url`，缺失时回退到 `paper_url`。
- 图片缺失的校验提示改为通用表述，不再限定为原论文图片。
- README 补充场景路由、产品稿格式、命令示例和两种 Skill 的规则入口。
- `paper-sharing` Skill 更新到 v22，明确其只负责论文分享场景。

### Fixed

- 修复新建稿件骨架仍写入论文引用块和“来源”图注的问题；骨架现在按 Skill 输出通用首段和章节。
- 补充产品 Skill、通用草稿骨架和 `source_url` 阅读原文的单元测试。

## [1.6.0] - 2026-12-16

### Changed

- Figure references must now be embedded in the sentence that analyzes the figure's method, data, or result. Standalone callout paragraphs such as "主结果见图6。" and "自纠正过程中的错误变化见图7。" are no longer allowed. Images may still appear before the analysis paragraph, but the reference itself belongs to the analysis sentence.
- The PPTAgent article merged all figure references into the surrounding analysis sentences.
- `paper-sharing` Skill updated to v21; README and daily prompt updated.

## [1.5.0] - 2026-12-16

### Added

- Per-image display width via the existing `{width=NN%}` caption suffix. Single-column figures and tables that look oversized at full body width can now be narrowed while keeping their figure numbers, captions, and in-text references unchanged.

### Fixed

- The renderer now applies `{width=NN%}` correctly. The previous style replacement looked for `max-width: 100%` with a space, while the actual image style was `max-width:100%`, so the suffix was ignored.

### Changed

- The PPTAgent article now displays single-column figures at 90% and single-column tables at 85%, while the full-width workflow figure and main results table remain at 100%.
- `paper-sharing` Skill updated to v20; README, daily prompt, and tests updated.

## [1.4.1] - 2026-12-16

### Changed

- The paper identity screenshot now sits after the first paragraph and before the research background. It is an exception to the image-reference rule: it is not numbered, needs no body reference, and has no explanatory sentence. The screenshot remains the paper identity block, with the caption only describing the paper title, authors, and institutions.
- `paper-sharing` Skill updated to v19; README and daily prompt updated to match. The PPTAgent article was re-edited to move its identity screenshot and remove the explanatory sentence.

## [1.4.0] - 2026-12-16

### Changed

- Covers now require both an illustration related to the paper's mechanism and one sentence summarizing the paper's central idea in a rigorous, scientific style.
- Every numbered in-text image must be referenced in the body with its figure number; captions cannot replace body references. The title-page identity screenshot also needs a clear reference in the body.
- Post-draft self-check now requires inspecting all four edges of every paper figure or table screenshot, including titles, table headers, captions, units, footnotes, and body text, so nothing is clipped. All image and table crops for the current PPTAgent article were recropped with wider margins.
- `paper-sharing` Skill updated to v18; README and daily prompt updated. The PPTAgent cover was rebuilt with the workflow illustration and a one-sentence summary.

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

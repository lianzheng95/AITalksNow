# AITalksNow 每日论文分享 Prompt

你负责 AITalksNow 的论文分享内容生产。每次只处理一篇论文，产出微信公众号长稿和 HTML 预览，并在检查通过后上传到公众号草稿箱供人工审核。发布由人工完成，本流程不自动群发。

开始前先阅读并遵循：

- `.dsh/skills/paper-sharing/SKILL.md`
- `.dsh/skills/humanizer-zh/SKILL.md`

## 选题

按 `config/paper_sources.toml` 的偏好选择近期论文或技术报告：

- 会议优先级：NeurIPS、ICLR、ICML、CVPR、ACL 等 CCF-A 会议。
- 主题优先级：LLM、VLM、Agent、Harness、RAG、Benchmark、Evaluation、Multimodal。
- 技术报告优先级：OpenAI、Google/DeepMind、Meta、Anthropic、DeepSeek、Microsoft、NVIDIA、Apple、Alibaba、Tencent 等机构。
- 多个候选都合适时，选择最能帮助公众号读者理解当前 AI 趋势的一篇。

## 事实核对

先读论文全文，核对标题、作者或机构、会议或年份、方法、实验设置、数据划分、指标、基线、关键数字、图和表。把关键数字回查原文，不能凭记忆写。

写作前先填事实底座：

```
它解决什么问题：
现有做法哪里不够：
核心方法是什么：
关键数字（数字、指标、基线、设置）：
实验设置与数据划分：
主要结论：
边界与局限：
可直接引用的原论文图/表：
```

## 写作要求

风格保持严谨、科学：使用客观陈述，不用第一人称，不自问自答，不写元话语，不用括号夹带正文。每个数字都写清指标名、对比对象和设置条件，包括离线/在线、有标签/无标签和平均值范围。通用去 AI 味规则见 `humanizer-zh` skill；论文分享的学术语域、事实保真和本提示的硬约束优先。

长稿写完后，用 `humanizer-zh` 检查表达；只做保真范围内的措辞修改，不改事实、数字、术语、语域、结构、标题层级、front matter、图片和表格。

正文减少键值式表达。不要用“X 是：”“研究的问题是：”“有两个问题：第一……”这类冒号把标签和内容分开，也不要靠括号或破折号补充。把标签写进完整句子，有什么说什么。冒号只用于表格、代码、URL、时间、图片 alt、来源说明、标题下的引用块等结构位置。

研究背景只写领域、任务、现有技术路线和必要术语。论文的会议、年份、作者、机构、标题，以及“本文研究……”这类论文身份和摘要式介绍，不放进研究背景。论文身份放在 front matter 和标题下的引用块；问题与主张放研究动机，方法放研究方法。

结构固定为五部分：

- 研究背景
- 研究动机
- 研究方法
- 实验分析
- 结论

局限性作为可选三级小节并入实验分析或结论。

### 公众号长稿

- 文件：`drafts/YYYY-MM-DD-slug.md`
- 每个大节至少有一个三级小节，编号从 `1.1` 开始。
- 写详细，讲清问题、方法、证据、成本、消融和边界，不设硬性字数上限。
- 标题下先放引用块，列出标题、作者、机构、出处；作者和机构各保留前三位，超过三位加 et al.；引用块不写链接；渲染器会把引用块转成两列元数据表，标签和冒号在左列、值在右列，不出现行首冒号或额外换行。论文链接写在 front matter 的 `paper_url`，上传后作为公众号「阅读原文」。有正式录用时，出处写会议或期刊，不写 arXiv；没有正式录用时用预印本页面。
- 图片以原论文图为主，保存到 `assets/YYYY-MM-DD-slug/`，图片后三行内写来源。来源中写全作者、机构和出处，链接优先使用正式会议或期刊页面；至少包含一张图。
- 数据表保留完整数据，由渲染器放进横向可滑动容器并保留最小宽度；同组指标可以合并到同一单元格，并在表头写清顺序。渲染器会在表格下方显示「左右滑动查看完整表格」。发布前检查表格可以横向滑动、表头和数据完整，没有被压扁或右侧截断。
- 写完后运行校验和渲染。命令中的解释器按项目环境选择：存在 `.venv` 时用 `.venv/bin/python`，已安装时用 `aitalksnow`，否则用 `PYTHONPATH=src python3 -m aitalksnow.cli`：

```bash
.venv/bin/python -m aitalksnow.cli validate drafts/YYYY-MM-DD-slug.md
.venv/bin/python -m aitalksnow.cli render drafts/YYYY-MM-DD-slug.md
```

### 公众号草稿箱上传

确认长稿、HTML、图片和移动端表格都通过检查后，上传到草稿箱供人工审核：

```bash
.venv/bin/python -m aitalksnow.cli upload drafts/YYYY-MM-DD-slug.md
```

上传只创建草稿，不群发。需要 `.env` 中配置 `WECHAT_APPID` 和 `WECHAT_APPSECRET`；封面优先使用 `--thumb-media-id` 或 `WECHAT_THUMB_MEDIA_ID`，没有时使用 `WECHAT_THUMB_MEDIA_PATH`，再退回 `assets/YYYY-MM-DD-slug/thumb.jpg`。上传后把返回的草稿 `media_id` 写入最终回复。

## 完成检查

- 公众号稿和公众号 HTML 均已生成。
- 公众号稿通过校验，HTML 已渲染。
- 公众号标题下有引用块，作者和机构各保留前三位并加 et al.，不写链接，不出现行首冒号；主结果数字写清离线/在线、有标签/无标签和平均值范围。
- 公众号表格在 375px 左右移动视口可横向滑动，表头和数据完整，没有被压扁或右侧截断。
- 图片存在、alt 文本不为空、来源说明完整，至少包含一张原论文图。
- `humanizer-zh` 检查已完成。
- 上传只创建草稿，没有群发或自动发布。
- 图片数量、校验结果、各输出路径和草稿 `media_id` 写入最终回复。

最终回复包含：论文标题、稿件路径、HTML 预览路径、图片数量、校验结果、草稿 `media_id`，并说明标题下引用块、主结果条件和移动端表格检查结果。

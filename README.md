# AITalksNow

![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

AITalksNow 是一个面向微信公众号的论文分享内容生产工具。它把一篇论文整理成五段式长稿，渲染为适配手机阅读的公众号 HTML，并在人工审核后上传到公众号草稿箱。

当前版本：**1.3.0**（2026-12-15）。项目目前只聚焦微信公众号，不包含小红书或其它渠道的发布流程。

## 目录

- [核心能力](#核心能力)
- [工作流](#工作流)
- [环境要求](#环境要求)
- [安装](#安装)
- [配置公众号](#配置公众号)
- [使用方式](#使用方式)
- [稿件格式与写作标准](#稿件格式与写作标准)
- [公众号接口限制](#公众号接口限制)
- [仓库结构](#仓库结构)
- [开发与测试](#开发与测试)
- [安全与隐私](#安全与隐私)
- [版本规范](#版本规范)
- [贡献](#贡献)
- [License](#license)

## 核心能力

- **论文分享 Skill**：流程、五段结构、写作标准、图片与表格规则固化在 `.dsh/skills/paper-sharing/`，可被 DeepSeek Harness 自动发现。
- **严谨的学术写作约束**：研究背景只写领域背景；主结果写清指标、基线、离线/在线、有标签/无标签和平均值范围；标题下优先使用原论文首页标题、作者、机构截图。
- **去 AI 味检查**：集成公开的 [Humanizer-zh](https://github.com/op7418/Humanizer-zh) Skill，用于成稿后的表达检查；写作事实和学术语域约束仍然优先。
- **原论文图表优先**：论文图、表优先直接截取原表作为图片，不重绘表格；图片按普通图片展示、点击放大；无法截图时才使用两列元数据表和 fallback 表格。
- **草稿箱上传**：自动上传封面和正文图片，替换图片 URL，并创建公众号草稿；不会群发，也不会自动发布。
- **原论文图片提取**：可从 PDF 中保守提取论文图片，供长稿引用。
- **可复用配置**：所有账号、密钥和本地内容路径都通过 `.env` 和本地目录配置，仓库本身不包含个人凭证或私密稿件。

## 工作流

```mermaid
flowchart LR
    A[论文 / PDF] --> B[事实核对与事实底座]
    B --> C[五段式长稿]
    C --> D[validate 校验]
    D --> E[render 生成 HTML]
    E --> F[移动端排版检查]
    F --> G[humanizer-zh 表达检查]
    G --> H[upload 上传草稿箱]
    H --> I[人工审核与发布]
```

仓库只负责内容生产和草稿箱写入。最终发布由作者在公众号后台完成。

## 环境要求

- Python 3.9 或更高版本。
- 一个已注册的微信公众号；上传草稿需要公众号的 `AppID` 和 `AppSecret`，并且调用接口的机器 IP 已加入白名单。
- 草稿箱、素材和图文内图片上传接口的权限。部分账号可能需要完成微信认证，以开发者平台的接口权限页为准。
- 可选：`PyMuPDF`，仅在需要从 PDF 提取图片时安装。

项目不依赖 Pillow。HTML 渲染、Skill 校验和上传逻辑只使用 Python 标准库和可选的 PyMuPDF。

## 安装

建议使用虚拟环境和可编辑安装：

```bash
git clone https://github.com/lianzheng95/AITalksNow.git
cd AITalksNow
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -U pip setuptools
python3 -m pip install -e .
```

需要 PDF 图片提取时：

```bash
python3 -m pip install -e ".[pdf]"
```

如果不安装，也可以直接从源码运行：

```bash
PYTHONPATH=src python3 -m aitalksnow.cli --help
```

## 配置公众号

复制环境变量示例：

```bash
cp .env.example .env
```

然后填写：

```dotenv
WECHAT_APPID=
WECHAT_APPSECRET=
WECHAT_THUMB_MEDIA_ID=
WECHAT_THUMB_MEDIA_PATH=
WECHAT_AUTHOR=AITalksNow
```

| 变量 | 是否必需 | 说明 |
|---|---|---|
| `WECHAT_APPID` | 上传时必需 | 公众号开发者 ID。 |
| `WECHAT_APPSECRET` | 上传时必需 | 公众号开发者密钥。只在本地保存，不要提交到仓库。 |
| `WECHAT_THUMB_MEDIA_ID` | 可选 | 已上传到素材库的封面永久素材 ID。 |
| `WECHAT_THUMB_MEDIA_PATH` | 可选 | 本地封面图路径；优先级低于 `WECHAT_THUMB_MEDIA_ID`。 |
| `WECHAT_AUTHOR` | 可选 | 文章作者名，默认 `AITalksNow`；可改成自己的笔名。 |

如果没有配置封面素材，上传脚本会自动使用 `assets/YYYY-MM-DD-slug/thumb.jpg`。

### 获取 AppID 和 AppSecret

微信官方已把公众号的「开发接口管理」迁移到微信开发者平台：

1. 用管理员或开发者微信扫码登录 [微信开发者平台](https://developers.weixin.qq.com/platform/)。
2. 进入「我的业务 → 公众号/服务号 → 基础信息」。
3. **AppID**：在「基础信息」中查看「开发者ID(AppID)」；也可以在微信公众平台的「设置与开发 → 账号设置 → 账号详情 → 注册信息」中查看。
4. **AppSecret**：在「基础信息 → 开发密钥」中启用或重置。AppSecret 不会长期保存和显示，重置后旧密钥约 10 分钟后失效，新密钥只显示一次，需要立即复制保存。只有管理员或开发者可以操作；部分账号可能需要先完成实名或微信认证。
5. **API IP 白名单**：在「开发密钥 → API IP 白名单」中添加调用接口机器的公网出口 IP。未加入白名单时，微信会返回错误码 `40164`。
6. **接口权限**：在「接口管理 → 接口权限与额度」确认草稿箱、素材和上传图文内图片权限。草稿箱接口可能要求公众号已完成微信认证，以接口权限页和实际返回为准。

查看当前公网出口 IP：

```bash
curl -s https://ipinfo.io/ip
curl -s https://icanhazip.com
```

也可以打开 [myip.ipip.net](https://myip.ipip.net)。不要填写 `192.168.x.x`、`10.x.x.x` 等局域网地址。如果使用 VPN、代理或云服务器，需要填写实际访问微信接口的出口 IP；家庭宽带的公网 IP 可能变化，出现 `40164` 时应重新检查。

> 不要把 AppSecret 发到聊天、截图、Issue 或提交记录中。`.env` 已被 `.gitignore` 忽略。

## 使用方式

CLI 入口为 `aitalksnow`（安装后）或 `python -m aitalksnow.cli`（源码运行）。

| 命令 | 用途 |
|---|---|
| `new-draft` | 创建五段式公众号长稿骨架。 |
| `validate` | 校验 front matter、五个必填章节、图片和三级小节。 |
| `render` | 渲染公众号 HTML 预览。 |
| `extract-images` | 从 PDF 提取原论文图片。 |
| `upload` | 上传封面和正文图片，并创建公众号草稿。 |

### 创建稿件

```bash
aitalksnow new-draft \
  --title "中文标题" \
  --paper-url "https://example.com/paper" \
  --venue "ICLR 2026" \
  --authors "作者"
```

### 校验与渲染

```bash
aitalksnow validate drafts/YYYY-MM-DD-slug.md
aitalksnow render drafts/YYYY-MM-DD-slug.md
```

### 提取原论文图片

```bash
aitalksnow extract-images papers/paper.pdf --out-dir assets/YYYY-MM-DD-slug
```

### 上传草稿箱

```bash
aitalksnow upload drafts/YYYY-MM-DD-slug.md
```

也可以指定封面永久素材 ID：

```bash
aitalksnow upload drafts/YYYY-MM-DD-slug.md --thumb-media-id MEDIA_ID
```

上传成功后，命令会返回草稿的 `media_id`。此时文章只进入草稿箱，尚未发布。草稿上传不会替换已经发布的文章；要更新已发布内容，需要从最新草稿重新发布或替换。同名旧草稿会干扰审核，上传后只保留最新一条。

## 稿件格式与写作标准

公众号长稿放在 `drafts/YYYY-MM-DD-slug.md`，使用 YAML front matter：

```yaml
---
status: review
skill: paper-sharing
title: 中文标题
paper_title: 原论文标题
paper_url: 正式会议/期刊页面或预印本链接
venue: 会议/期刊/预印本
authors: 作者
date: YYYY-MM-DD
slug: slug
wechat_author: AITalksNow
digest: 120 字以内摘要
---
```

结构固定为五部分：

1. 研究背景
2. 研究动机
3. 研究方法
4. 实验分析
5. 结论

每个大节至少包含一个三级小节；局限性作为可选三级小节并入实验分析或结论。完整写作规则见 [paper-sharing SKILL.md](.dsh/skills/paper-sharing/SKILL.md)。

### 标题下的论文身份区

长稿在 H1 下放置原论文首页的标题、作者、机构截图，保留原排版：

```markdown
![原论文标题、作者与机构](../assets/YYYY-MM-DD-slug/paper-title-authors.png)
```

截图只包含标题、作者、机构和出处页眉，不带邮箱、个人主页、脚注或摘要；图注不写「来源」。论文链接写入 front matter 的 `paper_url`，上传后作为公众号「阅读原文」。

如果无法截取原论文首页，才使用两列元数据表作为 fallback：作者和机构各保留前三位，超过三位加 `et al.`，不写链接，也不出现行首冒号。

### 图片与表格

- 图片以原论文图为主，保存到 `assets/YYYY-MM-DD-slug/`；所有图像按全文顺序统一编号（图1、图2、…），原论文表格截图也继续使用图号，正文引用图号；图注只写图号和内容，不写「来源」，也不放链接。
- 论文表格优先直接截取原表，保留表头、行列、脚注和单位；原表截图作为图像按全文顺序编号（如图4、图5、图6），图片本身保留原论文 Table 标签；按普通图片展示，点击放大，不套横向滑动容器；不要重绘表格。
- 只有无法获取原表时，才使用 Markdown 表格 fallback；渲染器会将 fallback 表格放入横向可滑动容器并显示「左右滑动查看完整表格」。
- 发布前用 375px 左右移动视口检查图片清晰、表格内容完整；只有 fallback Markdown 表格需要检查横向滑动。

## 公众号接口限制

上传脚本按微信草稿接口的约束处理内容：

| 字段 | 限制 |
|---|---|
| 标题 | 最多 32 个字符 |
| 作者 | 最多 16 个字符 |
| 摘要 | 最多 120 个字符 |
| 正文 HTML | 少于 20,000 个字符，且小于 1MB |

如果正文超过限制，`upload` 会在创建草稿前报错，避免产生不完整的草稿。渲染器已压缩内联样式，为长文留出字符余量。

## 仓库结构

```text
.
├── .dsh/skills/                 # 项目级 DSH Skills
│   ├── paper-sharing/           # 论文分享 SOP
│   │   ├── SKILL.md
│   │   └── skill.json           # 章节、元数据、公众号约束
│   └── humanizer-zh/            # 去 AI 味 Skill（MIT）
├── config/                      # 选题偏好与每日流程配置
├── prompts/                     # 每日内容生产 Prompt
├── src/aitalksnow/              # 核心代码
│   ├── cli.py                   # 命令行入口
│   ├── skills.py                # Skill 清单加载与频道识别
│   ├── drafts.py                # 稿件解析、五段校验、草稿骨架
│   ├── renderer.py              # 公众号 HTML 渲染
│   ├── wechat.py                # 公众号上传与草稿箱
│   ├── images.py                # PDF 图片提取
│   └── env.py                   # 项目级 .env 读取
├── src/wechat_paper_bot/        # 旧包名兼容层
├── templates/                   # 公众号 HTML 模板
├── tests/                       # 单元测试
├── .env.example                 # 环境变量示例
├── CHANGELOG.md
├── pyproject.toml
└── README.md
```

`drafts/`、`assets/`、`output/`、`papers/` 是本地内容目录，只提交 `.gitkeep` 占位文件。克隆后可以直接创建自己的稿件、图片和预览，不依赖任何个人文件。

## 开发与测试

运行测试：

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

当前测试覆盖：

- Skill manifest 与五个必需章节；
- 局限性小节的位置约束；
- 公众号长稿校验与 HTML 渲染；
- 原表图片普通展示、fallback 表格最小宽度和滑动提示；
- fallback 引用块两列元数据表；
- 图注不含「来源」；
- 草稿骨架与旧包名兼容；
- 上传配置、默认封面路径、标题/作者/摘要限制。

测试不依赖 Pillow 或网络；上传相关的网络调用不在单元测试中执行。

## 安全与隐私

- **不要提交 `.env`**。项目只提供 `.env.example`；`.env`、`.env.*`、`*.key`、`*.pem` 等凭据文件均在 `.gitignore` 中。
- **不要提交个人内容**。`drafts/`、`assets/`、`output/`、`papers/` 下的长稿、论文 PDF、图片、渲染 HTML 和本地素材均被忽略。
- **AppSecret 只保存在本地**。如果 AppSecret 曾出现在聊天、Issue 或日志中，请在开发者平台重置，并更新 `.env`。
- **提交前检查**：

  ```bash
  git status --short
  git diff --cached
  git check-ignore -v .env
  ```

- **使用 GitHub noreply 邮箱提交**，避免把个人邮箱写入公开的 Git 提交历史。
- 默认作者已改为中性的 `AITalksNow`；需要个人署名时，在 `.env` 中设置 `WECHAT_AUTHOR`。

## 版本规范

项目使用 `x.y.z` 语义化版本：

- `x`：发布版本（release）
- `y`：新增需求或功能（minor）
- `z`：缺陷修复（patch）

版本变更记录见 [CHANGELOG.md](CHANGELOG.md)。当前版本为 `1.3.0`。

## 贡献

欢迎提交 Issue 或 Pull Request。提交前请：

1. 运行测试并确保通过。
2. 保持事实保真和学术语域，不以压缩信息为代价换取更短篇幅。
3. 不提交 `.env`、真实密钥、个人稿件、论文 PDF 或未授权图片。
4. 新增结构约束时同步更新 `skill.json`、`SKILL.md`、测试和 `CHANGELOG.md`。

## License

[MIT](LICENSE)

# 微信读书 EPUB 排版规范（真机实测）

**WeRead EPUB Style Compliance — real-device tested**

把「哪些排版手段在微信读书里还活着」从猜测变成可复现的事实，并以 **AI 可直接加载的 skill** 形式交付。

> 结论全部来自真机逐屏实测：自造 17 章 / 78 探针样张书导入微信读书，逐条判读渲染结果，关键歧义处做像素级测量。未验证的一律标注「待真机确认」，不写成实测结论。

## English summary

This repo documents, with **real-device testing**, which EPUB/CSS features actually render in **WeChat Reading (微信读书)** — a self-developed (non-WebView) engine that silently rewrites or drops a lot of standard CSS. It ships an AI-loadable skill (`SKILL.md`), ready-to-paste CSS recipes, a 17-chapter / 78-probe **specimen EPUB** you can import and verify yourself, and a machine-readable rule baseline (`docs/style-support.json`). Docs and specimen: CC BY 4.0. Not affiliated with Tencent or WeRead.

## 这是什么 / 为什么值得信

- **不是经验之谈**：每条结论都能用仓库里的样张书复现——探针带编号（`T17.7`、`T01.1`…），导入后在 App 内搜索编号即可定位到对应屏幕。
- **告诉你代价**：除了「能不能用」，还写明「写错了会怎样」。微信读书的多数失效是**静默失败**——不报错，直接回退黑体或吞掉间距，最容易误判成「字体授权没下」或「缓存没刷」。
- **分级标注**：结论按证据强度区分「真机实测」「未真机验证」；`docs/` 里的历史基线会保留原貌并标注已被推翻的条目。
- **口径统一**：不区分 macOS / iOS（同为 ARM、同一渲染引擎），结论通用。

## 三条铁律（先记这三条，能避免 90% 的白工）

| 铁律 | 写法 | 违反了会怎样 |
|---|---|---|
| 只认**扁平单类名** | `.quote-kai { }` | 后代选择器、伪类、`@media` 时灵时不灵；**连内联 `style="…"` 都会被拆掉** |
| `text-indent` / `line-height` 被 App 接管 | 不写 | 写了也白写：2em 与 0 的首行左缘像素位置相同；行距只跟全局设置走 |
| 硬分页只能**拆 spine 文件** | 一章一文件 | `page-break-*` / `break-inside` 全部无效 |

另有三个「写法看着对、真机就是失效」的坑，细节见 `SKILL.md`：`font-family` 冒号后少一个空格会被整条丢弃；EPUB2 封装的书架封面常不显示；标题外面套块级 `div` 会让两行标题间距放大到约 2 倍且收不回来。

## 仓库结构

```
├── SKILL.md                    规范主文件（六节：三条铁律 / 可抄配方 / 自检清单 / 资产 / 用法 / 书城匹配）
├── README.md                   本文件
├── LICENSE                     CC BY 4.0
├── assets/
│   ├── weread-safe.css         扁平单类名 CSS 模板，可直接放进 EPUB
│   └── note-badge-48.png       「注」字角标（48×48 透明底），点击可弹出注释框
├── references/
│   └── bookstore-matching.md   导入书被识别为书城原书的完整 SOP
├── docs/                       2026-10-04 历史基线（结论以 SKILL.md 为准）
│   ├── weread-epub-style-support.md
│   └── style-support.json      24 条规则：10 死 / 4 灰 / 10 活
└── epub/
    └── weread-epub-style-specimen-1.0.epub   17 章 / 78 探针样张书
```

## 怎么用

**作为 AI skill**：把整个目录放进支持 `SKILL.md` 的 agent 的 skills 目录（WorkBuddy 为 `~/.workbuddy/skills/`），之后说「按微信读书规范转 EPUB」「引文要楷体棕色」之类的需求即会自动触发。`SKILL.md` 是唯一入口；规则表在 §一–§三，配方在 §二，出书自检清单在 §三末。

**作为人工规则手册**：直接读 `SKILL.md`；要生成 CSS 就从 `assets/weread-safe.css` 抄起，别从零写。

**只想要规则数据**：`docs/style-support.json` 的 `rules[]` 带 `status`（allowed / gray / dead）+ `reason` + `alternative`，可被脚本直接消费。注意它是**历史基线**，R08 / R11 已被推翻（文件内 `_deprecated` 有说明）。

## 用样张书自测（3 步）

1. 下载 `epub/weread-epub-style-specimen-1.0.epub`（或在 Release 里取附件）。
2. 导入微信读书：App 底部「书架」→ 右上角「+」→「从本地导入」；网页版 weread.qq.com 也有「导入书籍」。
3. App 内搜索探针编号定位：`T17.7`（楷体 + 棕色引文）、`T01.1`（首行缩进被接管）等，逐条对照 `SKILL.md` 的预期结果。

配方已经写在本仓库里，**不需要解析 EPUB 内部**——样张书只是「验收标准」的锚点。

## 证据与已知局限

- 19 张真机截图与样张书构建脚本**未随本仓库发布**；`docs/style-support.json` 里 `evidence_image` 的路径是历史索引，在仓库内打不开。
- `docs/` 是 2026-10-04 基线，`SKILL.md` 已更新到 v1.6.0（2026-11-25）。冲突时以 `SKILL.md` 为准，已知差异见 `_deprecated.overridden_rules`。
- 结论基于特定版本的微信读书 App，更新后行为可能变化。欢迎拿样张书复现任何一条结论；不符请开 issue 并附探针编号。

## 许可

文档、规则、样张书、图标：[CC BY 4.0](LICENSE) —— 转载或改编请署名并注明来源链接。

© 2026 ShannonChenCHN

## 与前身仓库的关系

本仓库取代 `weread-epub-style-support`（2026-10-04 建立，已退役）。内容按「skill 即单一真源」重组：规范正文进入 `SKILL.md`，原「支持度报告」并入 `docs/` 作为历史基线。原仓库的构建脚本、19 张截图、`AGENTS.md`、`llms.txt` 未迁移。

**非官方**：本项目与腾讯 / 微信读书无隶属关系，相关商标归各自所有者。

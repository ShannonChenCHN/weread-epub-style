# 微信读书 EPUB 排版规范（真机实测）

**WeRead EPUB Style Compliance — real-device tested**

把「哪些排版手段在微信读书里还活着」从猜测变成可复现的事实，并以 **AI 可直接加载的 skill** 形式交付。

> 结论全部来自真机逐屏实测：早期用一本 17 章 / 78 探针的样张书逐条判读，现在由仓库里这本 4 章的《微信读书EPUB样板书》做全量回归。未验证的一律标注「待真机确认」，不写成实测结论。

## English summary

This repo documents, with **real-device testing**, which EPUB/CSS features actually render in **WeChat Reading (微信读书)** — a self-developed (non-WebView) engine that silently rewrites or drops a lot of standard CSS. It ships an AI-loadable skill (`SKILL.md`), ready-to-paste CSS recipes, and a **4-chapter sample book** (《微信读书EPUB样板书》) with its **full source under `epub/src`**: rebuild it with one command, import it, and check every claim yourself. Docs, stylesheet and sample book are CC BY 4.0. Not affiliated with Tencent or WeRead.

## 这是什么 / 为什么值得信

- **不是经验之谈**：每条结论都能用仓库里的样板书复现——它把章扉页、引文、图注、弹注、分隔线、落款这些版式装进一本真书里，导入后翻到对应页即可对照。
- **告诉你代价**：除了「能不能用」，还写明「写错了会怎样」。微信读书的多数失效是**静默失败**——不报错，直接回退黑体或吞掉间距，最容易误判成「字体授权没下」或「缓存没刷」。
- **可重建**：样板书带源码与构建脚本，一条命令从 `epub/src` 重新装出成品，构建过程自带断言（样式表必须与模板逐字节一致、不许内联样式、字数下限等）。
- **分级标注**：结论按证据强度区分「真机实测」「组合用法未单测」。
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
└── epub/
    ├── weread-epub-style-sample-1.0.epub   成品样板书（4 章 / 24 个 xhtml）
    ├── build_sample.py                     装配 + 断言 + 打包（仅标准库）
    ├── make_images.py                      一次性出图脚本（产物已入库，构建不依赖它）
    └── src/                                样板书源码：mimetype + META-INF + OEBPS
        └── OEBPS/  style.css（= assets/weread-safe.css 的逐字节副本）
                    cip-page.css（只挂版权页与章扉页的整页底色）
                    24 个 xhtml · images/（封面、注字角标、两张示意图、一张表格截图、一张公式图、短分隔线）
```

## 怎么用

**作为 AI skill**：把整个目录放进支持 `SKILL.md` 的 agent 的 skills 目录（WorkBuddy 为 `~/.workbuddy/skills/`），之后说「按微信读书规范转 EPUB」「引文要楷体」之类的需求即会自动触发。`SKILL.md` 是唯一入口；规则表在 §一–§三，配方在 §二，出书自检清单在 §三末。

**作为人工规则手册**：直接读 `SKILL.md`；要生成 CSS 就从 `assets/weread-safe.css` 抄起，别从零写。

**只想要 CSS 模板**：`assets/weread-safe.css` 就是完整模板，含章扉页、版权页、题记、专栏（描边与带底色两式）、图注、引文、落款等 85 条扁平类名规则；`epub/src/OEBPS/style.css` 是它在样板书里的逐字节副本（构建脚本会断言两者一致）。

**想重建样板书**：

```bash
python3 epub/build_sample.py --sync-css   # 同步模板后打包，自带校验
python3 epub/build_sample.py --check      # 只校验，不出包
```

## 用样板书自测（3 步）

1. 下载 `epub/weread-epub-style-sample-1.0.epub`（或在 Release 里取附件）。
2. 导入微信读书：App 底部「书架」→ 右上角「+」→「从本地导入」；网页版 weread.qq.com 也有「导入书籍」。
3. 逐页对照 `SKILL.md` 的预期结果，最快的五处是：
   - **2.1「引文」** —— 楷体（颜色随正文），左灰竖线的两种变体，出处与引文同色同字号；
   - **3.2「线与底色」** —— 通栏线与短分隔线并排，前者是标签、后者是图片，都是 1px；
   - **2.2「图与表」** —— 一张画成图片的表，四边无留白，表题在上、表注在下，楷体黑字居中；
   - **2.4「框与注」** —— 行内「注」字角标，点一下是否弹出注文；旁边那道专栏框只看外框；
   - **版权页与题记** —— CIP 版式是否贴紧成块、留白是否落在书名行上方；题记那一句引文是否居中、上下留白是否均衡。

配方已经写在本仓库里，**不需要解析 EPUB 内部**——样板书只是「验收标准」的锚点。

## 样板书里有什么

4 章、约 0.75 万字、24 个 xhtml，手机端约 32 屏。**按手册排，不按散文排**：每条样式一屏，次序固定为「规则 → 示例 → 用法（类名与最短代码）」，目录里一条样式一项，翻到就能抄。

四章即四类：第一章**骨架**（文件与包、标题与类名、字号字距行距），第二章**版式**（引文、图与表、公式、框与注），第三章**屏幕**（重排、线与底色），第四章**交付**（打包、出书前自检清单）。书里出现的版式本身就是示例：封面、书名页、作者简介、内容简介、版权页（CIP 版式 + 整页底色）、题记、前言、四张章扉页、十一节样式正文、后记（落款）。目录交给阅读器自带的导航，书里不再排一页文字目录。

它是**虚构设定的排版示例**：书名与作者署名为本项目所有，正文为原创文字，讲的就是这份稿子怎么变成这本书；版权页的 CIP 块只借版式，不含真实在版编目数据。

## 证据与已知局限

- 早期那本 17 章 / 78 探针的样张书**未随本仓库发布**，其中的结论已经并入 `SKILL.md`；仓库只保留这本按真书形态重做的样板书。
- 结论基于特定版本的微信读书 App，更新后行为可能变化。欢迎拿样板书复现任何一条结论；不符请开 issue 并写明章节、设备与 App 版本。
- 样板书作者署名用的是笔名「大肥鱼」、出版者是「大肥鱼虚拟出版社」，导入后**不会**与书城任何条目关联（没有推荐值、作者不可点），这是预期行为，不是 bug。

## 许可

文档、样式表、样板书：[CC BY 4.0](LICENSE) —— 转载或改编请署名并注明来源链接。

© 2026 大肥鱼

## 与前身仓库的关系

本仓库取代 `weread-epub-style-support`（2026-10-04 建立，已退役）。内容按「skill 即单一真源」重组：规范正文进入 `SKILL.md`，可复现资产换成一本带源码的样板书。原仓库的构建脚本、19 张截图、`AGENTS.md`、`llms.txt` 与两份历史基线文档（`docs/`）未迁移（v1.7.0 起移除）。

**非官方**：本项目与腾讯 / 微信读书无隶属关系，相关商标归各自所有者。

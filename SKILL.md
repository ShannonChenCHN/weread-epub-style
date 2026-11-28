---
name: weread-epub-style
display_name: 微信读书 EPUB 排版规范
display_name_en: WeRead EPUB Style Compliance
description_zh: >
  按"微信读书真机实测"结论生成或改造 EPUB 的 CSS 与结构，一次做对、不用导入后反复试。包含可直接抄的引用块配方（楷体+棕色，书城书同款字体栈）、左灰竖线引用块、活/死/灰规则表与出书自检清单，
  并随附一份已验证的扁平单类名 CSS 模板；另含**「注」字图片角标脚注**完整配方（点击可弹出注释框，2026-11-01 真机实测）
  及其随附的 48px 透明底 PNG 图标。
description_en: Generate or retrofit EPUB CSS/structure that actually renders in WeChat Reading (WeRead), based on real-device test results. Ships ready-to-paste quotation-block recipes (kai font + brown, same font stack as store books), a validated flat-class CSS template, allowed/dead/gray rule tables and a pre-ship checklist.
description: >
  微信读书 App 对自制 EPUB 的排版支持规范（真机实测版）。当用户要"转 EPUB 给微信读书""按微信读书规范排版"
  "做成微信读书能正常显示的电子书""检查这份 CSS 在微信读书里能不能用"，或想要某种具体版式效果——
  尤其"引用块像《金钱心理学》那样（楷体+棕色字体）""引文换楷体""加注释样式""目录/分页"
  "为什么我的样式导入微信读书后没生效"时使用。
  核心是一句话能落地的三条铁律：只认扁平单类名、text-indent/line-height 被 App 接管、
  硬分页只能拆 spine 文件。附 assets/weread-safe.css 模板可直接套用，
  以及一本可导入对照的**样板书**（4 章、源码与构建脚本同仓，一条命令重建）。
  脚注要「点击弹出注释框」时走 §2b 的图片角标方案（已真机验证），附 assets/note-badge-48.png 图标。
  导入书想被微信读书「识别到原书」（推荐值 / 蓝色可点作者）走 §六：`dc:title` / `dc:creator`
  与书城书名、作者名一致；书城同名条目多且不关联时换封面为目标条目详情页那张，
  详见 references/bookstore-matching.md（2026-11-10 / 11-25 真机确证）。
  触发词：微信读书排版、微信读书样式、weread 样式、epub 样式不生效、引用块楷体、引文楷体、
  楷体棕色、样式在微信读书失效、转 epub 给微信读书、自制 epub 排版、WeRead EPUB style、
  样板书、排版样书、示例书、sample book、按样板书里那段效果来、照 sample 做、
  **注字角标、注释角标、脚注、注释框、弹出注释、点注看注释、qqreader-footnote、note.png**、
  **识别到原书、导入书没有推荐值、微信读书推荐值、作者不可点、蓝色作者、关联书城、dc:creator、
  作者实体名、书城条目匹配、同名条目定向、封面决定匹配、换封面才有推荐值、下架书还能识别吗**、
  **标题间距、讲标题间距、章标题间距、两行标题、标题行距大、标题间距宽**。
category: 工具
version: 1.9.0
license: CC-BY-4.0
---

# 微信读书 EPUB 排版规范

> 结论来自真机逐屏实测：早期用一本 17 章 / 78 探针的样张书逐条判读，现在由随附的
> 《微信读书EPUB样板书》（4 章 / 22 个 xhtml）做全量回归。
> 可复现资产：成品 `epub/weread-epub-style-sample-1.0.epub`，源码 `epub/src/`（一条命令可重建）。
> 早期探针书未随仓库发布，其结论已全部并入本文件。

**表述口径（对外给结论时照此）**：谈微信读书的样式表现，结论一律只标「真机实测」；
**不区分 macOS / iOS**（同为 ARM、同一渲染引擎，结论通用）。未经过真机验证的，
必须写明「未真机验证 / 待真机确认」，不得混称为实测结论。

## 一、三条铁律（先记住这三条，能避免 90% 的白工）

1. **只认「扁平单类名」**。`.quote-kai { }` 可以；`.preRenderContent .quotation { }`、`p:first-child`、
   `::first-letter`、`@media` 全都不可靠（时而只有 color 活、时而全活），**连内联 `style="..."` 属性都会被拆掉**。
   → 一律改写成扁平单类名。
2. **`text-indent` 与 `line-height` 被 App 全局设置接管**（正文首行缩进 / 行距）。
   像素实测：`.px-ind`(2em) 与 `.px-flat`(text-indent:0) 的首行左缘**同为 224px**——写了也白写，别写。
3. **结构型元素基本全活**（标题阶梯、列表、表格、pre/code、blockquote、图片等比缩放、sup/sub、hr、emoji）；
   ⚠️ 但 `hr` 只会画线，**不能用来做短居中线**（右侧 % 边距失效 → 视觉居右），
   连续 `—` 字符也有断缝——**短分隔线一律用画进透明 PNG 的图片线**（见 §2.1）；
   死区集中在两处：**硬分页**（只能拆 spine 文件）、**跨文件锚点跳转**（点角标无反应）。
   ⚠️ 例外：**同文件内 `#id` 跳转真机可跳**
   （2026-10-10《薄世宁医学通识讲义》用户真机确认，多看系 `<a href="#fnN">` 有效）——
   做脚注前先问用户要「只做视觉标记」还是「保留跳转」。
   ✅ **「点击注字角标弹出注释框」可行（2026-11-01 真机实测，已推翻旧结论）**：正文插
   **图片形式的注字角标** `<img class="qqreader-footnote" src="Images/note.png" alt="注文…"/>`，
   点击该图**能正常弹出注释框**，与书城原版书一致——配方与图标做法见 §2b。
   ⚠️ 口径要分清：本次验证的是**图片角标**方案；**EPUB3 `epub:type="noteref"` 弹注**仍**未单独真机验证**
   （旧稿判为「内容平铺成普通段落」，属待复核），两者不可混为一谈；要用 `epub:type` 须先告知用户该路径未验证。
   字号必须用 `em/rem/%/pt`，**`px` 会被压回正文大小**。

### 三条铁律之外：三个致命易错项（2026-11-01 / 2026-11-16 真机踩坑，已验证）

这几个坑**不破任何上面的铁律**、写法「看起来都对」，但真机就是失效——
都是**静默失败**（不报错、直接回退黑体 / 不显示 / 间距失控），最容易让人误判成「字体授权没下」
、「缓存没刷新」或「这本书本身有问题」。均用两本书做对照实测确认，结论可靠。

1. **`font-family` 等声明冒号后必须留一个空格。**
   `font-family:"汉仪楷体S",…`（**冒号后无空格**）会被微信读书自研 CSS 解析器
   **整条丢弃该声明** → 整段回退全局字体（黑体），楷体直接失效。
   ✅ 正确写法：`font-family: "汉仪楷体S",…`（冒号后有空格）。
   - **证据**：《你的误区》原包用无空格写法，真机楷体**全失效**；同字体栈仅补一个空格后
     即恢复；对照书《经济学原理》(EPUB3) 一直用有空格写法，真机楷体正常。
   - ⚠️ 本 skill §1 / §2 的配方代码块此前也漏了空格，**已于 2026-11-01 修正**；
     随附 `assets/weread-safe.css` 模板一直是对的（有空格），直接抄模板或本文件修正后的配方即可。

2. **封面要让书架显示，整包必须是 EPUB3。**
   微信读书书架缩略图依赖 `properties="cover-image"`（**EPUB3 专属属性**）；
   若包是 **EPUB 2.0**，`properties="cover-image"` 被忽略，仅靠 `<meta name="cover">` 兜底，
   **书架封面经常不显示**（同样静默失败）。
   ✅ 正确做法：
   - OPF `package` 写 `version="3.0"`；
   - 封面图 `<item … media-type="image/jpeg" properties="cover-image"/>`；
   - 保留 `<meta name="cover" content="cover-image"/>` 双保险；
   - 生成合规 `nav.xhtml`（`<html><head>…</head><body><nav epub:type="toc">…</nav></body></html>`），
     并让 `spine` 的 `toc` 属性指向它（EPUB3 用 nav 而非 ncx）。
   - **证据**：《你的误区》原包 EPUB2 封面书架不显示，整包转 EPUB3 后解决；
     对照书《经济学原理》一直为 EPUB3，封面正常。
   - 注：封面**图片本身**无特殊要求（合法 baseline JPEG、尺寸 1000×1500 左右、无 ICC 即可），
     问题几乎都在封装版本号而非图。
   - ⚠️ **独立第二坑：ZIP 条目顺序（2026-11-18 真机确认）。** EPUB3 包若把
     `META-INF/container.xml` 和 `OEBPS/content.opf` 写在**整个 ZIP 的最末尾**，
     会出现：书放在书架外层能看到封面、打开分组也能看到封面，但**分组卡片 2×2 拼图里这本书那一格空白**
     （只有淡灰占位框），同组其他书的格子正常。真机验证：只把条目顺序改成
     `mimetype → META-INF/container.xml → OEBPS/content.opf → 其余按路径排序`，
     正文/CSS/图片一字不动，重导后分组封面即正常。推测分组拼图走流式/前置扫描读封面元数据，
     而书架外层与书内详情走另一路径（具体机制未验证，勿当实现原理引用）。
     - **证据**：《财富自由之路》v31（container/OPF 在末尾）分组首格空白；对照《大道：段永平投资问答录》
       （`package.py` 按路径排序，container/OPF 在第 2/3 位）分组封面正常。两书 OPF 配置**完全相同**：
       EPUB3、`meta name="cover"`、**都没有** `properties="cover-image"`、`spine toc="ncx"`、有 nav。
       v32 仅重排条目 + 换 UID 后用户真机确认修好。
     - 结论修正：**缺 `properties="cover-image"` 不是所有封面问题的解释**；外层书架能显示封面时，
       优先查 ZIP 条目顺序和分组拼图缓存，别盲目改 OPF 属性或封面图。
     - 生产写法（`zipfile`）：`mimetype` 必须第一且 `ZIP_STORED`，随后 `sorted(files)` 依次
       `z.writestr(p, files[p], ZIP_DEFLATED)`；别按内容生成顺序直接写。

3. **标题绝不能包在块级容器里（2026-11-16 真机探针书实证）。**
   `h1/h2` 外面套**任何块级包装 `div`**（哪怕只是为了留白加的一层包装），微信读书对
   「容器内标题」与「body 直下标题」走**不同排版路径**——两行标题（如「第 N 讲」+ 讲名）之间的
   **行间距被放大到约 2 倍**，且**作者 CSS 完全无法收紧**（与全局行距设置无关）。
   ✅ 正确做法：
   - 标题必须**直属 `<body>`**；
   - 扉页留白用**标题自身的 `margin`** 承担——margin 已真机验证**不影响两行间距**
     （探针：同样的标题，带上包装 div 间距宽、只挪 margin 到 h1 上间距正常）；
   - 两行标题用行内 `<span>` + `<br/>` 拆行（讲号 span 可控 `font-size`/`font-weight`），
     不要用块级 `div` 做小字讲号（旧方案同样间距失控）。
   - **证据**：《宏观经济学二十五讲》vs《大衰退年代》对照 + 7 探针书一次导入定案
     （2026-11-16，用户真机确认修复）：探针一（复刻带包装结构）与探针六（旧块级方案，也带包装）
     间距明显宽，探针二（同构无包装）紧、探针三（无包装 + 扉页边距挪 h1）也紧。
   - **方法论（排疑难必用）**：① 两本书版式对齐要按「**body 层级 → 元素结构 → CSS 属性**」
     **逐层比**，层级差藏在最外层，只比元素内部和 CSS 会连查几轮都不中；② 拿不准成因时做一本
     **探针书**（6~7 章，每章复刻一种结构变体 + 对照组），让用户一次导入截图即锁定元凶，
     远快于逐轮猜测修改。
   - **⚠️ 同一根因还会「吞掉垂直留白」（2026-11-16 真机确认）**：块级包装 `div` 不只放大标题行距，
     还会让它内部元素之间靠 `margin` 做的**垂直间距整段失效**——的现象是「写了留白节点 + margin，
     真机却完全看不到间距」。《渐行渐近的金融周期》版权页 CIP 核字号下的留白连改三轮
     （空 div、全角空格撑行盒、margin-top 单值）真机全部无效，**删掉外层 `<div class="copyright">`、
     让内容直挂 `<body>` 后一次生效**。即：**真机上「元素间留白」也要求该元素 body 直属**；
     照抄参考书的节点+CSS 却不移植其 body 层级，必然复现失败。排查顺序：先看留白元素外层有没有
     包装 div，再去调节点内容和 margin 值。

## 二、可直接抄的配方

### 1) 引文段：楷体 + 棕色（书城书 / 第三方书同款效果）

字体栈必须**整串复制**——微信读书走「内置字体识别（白名单式）」，
单独写「汉仪楷体S」或系统名（Kaiti SC / STKaiti / KaiTi）都会回退全局字体，只有这一整串能出楷体：

```css
.quote-kai {
  font-family: "汉仪楷体S","ETrump KaiTi","方正仿宋","FZFSJW--GB1-0","PingFang SC",-apple-system,"SF UI Text","Lucida Grande",STheiti,"Microsoft YaHei",sans-serif;
  color:brown;
}
```

```html
<p class="quote-kai">引文正文……</p>
```

> 该配方取自《金钱心理学》里 `.quotation` 的写法（原书用后代选择器 `.preRenderContent .quotation`，
> 在我们的实测里后代选择器属灰区，**生产一律降级为上面的扁平单类名**，效果一致）。
> 需要右对齐引文时另加一个类（如 `.quote-kai-right { text-align:right; }`）。
>
> **现成可验证样本（推荐先看这个）**：样板书 **第二章 §二「引文的两种姿态」** 把两种姿态
> 并排放着——独立成段的 `.quote-kai`，与带左竖线的 `.quote-kai-bq`，各配一行右对齐出处。
> 把 `epub/weread-epub-style-sample-1.0.epub` 导入微信读书翻到那一页，屏幕上呈现的
> 「楷体 + 棕色」就是这段 CSS 的最终效果——也就是本配方的验收标准。
> 字体栈必须整串照抄：只写「汉仪楷体S」、或写系统楷体名（Kaiti SC / STKaiti / KaiTi），
> 二者与基准段视觉无差别地一起回退成黑体。

### 1b) 宋体标题：只能靠「官方类名」，任何字体栈都无效（2026-10-11 真机五轮探针实测）

**结论**：微信读书引擎内置了一张「官方书类名 → 样式」的硬映射表，以下类名被强制渲染为宋体，
且**与 font-family、DOM 结构、元素标签（h1/p/div 皆可）无关**——连一个不引任何 CSS 的页面，
只要元素带这些类名之一，标题就是宋体。**字号由类名决定（同一类名换元素大小不变）**：

| 类名 | 内置效果 | 我们的 CSS 能否覆盖 |
|---|---|---|
| `firstTitle` | 宋体·一级（最大、加粗） | font-family ✗；`color` / `text-align` / `margin` ✓ |
| `secondTitle` | 宋体·二级（次大、加粗） | 同上 |
| `thirdTitle` | 宋体·三级（中等、加粗） | 同上 |
| `fourthTitle` | 宋体·四级（更小） | 同上 |
| `copyRightTitle` | 宋体·**大号但不加粗**（≈一级大小） | font-family ✗；`color` **锁黑**；对齐/间距 ✓ |

用法：**双类名可用**（保留自有语义类 + 叠加官方类，顺序无关）：

```html
<h1 class="part firstTitle">第一章 全球化</h1>      <!-- 章名页：一级 -->
<h1 class="tt firstTitle">第 1 讲 ……</h1>          <!-- 讲/节标题：同为一级 -->
<h3 class="sub thirdTitle">小标题……</h3>            <!-- 小节：三级 -->
<h1 class="cpytitle copyRightTitle">版权信息</h1>    <!-- 版权页标题：官方书同款 -->
```

**映射怎么选（对齐微信读书官方书排版惯例）**：官方版里「章」与「讲」标题通常是**同级**（都用 `firstTitle`），
`secondTitle` 留给需要再降一级的场景；版权页标题用 `copyRightTitle`（大号不加粗、锁黑），
与官方书版权页观感一致。层级不是越多越好——先对齐官方版，用户有明确层级诉求时再启用 second/fourthTitle。

**注意**：官方类名自带字号与字重，且**压过作者 CSS**，所以别再给标题写 `font-size` / `font-weight`（多半无效）；
能控的是 `color`（copyRightTitle 除外）、`text-align`、`margin`。

> **✅ 真机补充（2026-10-11，《财富自由之路》实测）**：`text-align` 覆盖在真机上确认生效。
> 该书的章标题用 `<h1 class="firstTitle">` + 作者 CSS `h1 { text-align: left }`，
> 微信读书端呈现**宋体大字 + 居左**（原书版式）。**要改标题对齐，改作者 CSS 的 `text-align` 即可，
> 不需要（也不能）用 `secondTitle`**——secondTitle 是「降一级字号」，与对齐无关，
> 换它只会把标题改小。别再对「标题怎么居中/居左」纠结官方类名。

反证与边界（探针 1~6 实测）：
* 自造宋体栈（中文名 / 英文内部名 / 系统名 Songti SC·STSong·SimSun / 整串串联）**全部无效**，
  一律回退阅读字体（用户若设「系统字体」则回退黑体）——宋体不能用字体栈做。
* 类名须**精确匹配**（`firstTitle-new` 不生效）；近义名 `subTitle` / `level2Title` / `chapterTitle` /
  `title` 均无效。家族名以官方导出 CSS 里出现过的为准（first/second/third/fourth + copyRightTitle）。
* **首行缩进只跟元素**：`h1/h2/h3` 不缩进，`p` 会缩进（`text-indent` 由 App 接管，改不动）——
  想让标题不缩进就用标题元素，不要用 `p`。
* 楷体不受此机制影响，**仍走整串字体栈**（见上一条）；`quotation` / `content` 等其它官方类名
  没有内置字体映射（探针实测无效果），完全听作者 CSS。

### 2) 引用块：左灰竖线

`blockquote` 原生渲染 border-left 竖线 + 缩进，显式 margin/padding 也生效：

```css
.bq {
  border-left:3px solid #d0d0d0;
  padding-left:1em;
  margin:1em 0;
}
.blockquote-kai {
  font-family: "汉仪楷体S","ETrump KaiTi","方正仿宋","FZFSJW--GB1-0","PingFang SC",-apple-system,"SF UI Text","Lucida Grande",STheiti,"Microsoft YaHei",sans-serif;
  color:brown;
  border-left:3px solid #d0d0d0;
  padding-left:1em;
}
```

两种风格可叠加：**竖线 = 引用块身份，楷体+棕色 = 书城书同款观感**。

### 2.1) 垂直留白与居中短线（《大道》项目实战，部分待真机复核）

- **✅ 垂直留白 = 空段占行 + `margin-top` 加大块间距，两者可叠加、真机均生效（2026-11-03 真机单变量探针×8 实证）**：
  - **空段占行：p 和 div 行为完全相同**——`<p class="x">　</p>` 与 `<div class="flat">　</div>`
    （全角空格撑行盒）真机都正常渲染为空行，**连渲染 6 个就是 6 行空白**（P02=P04=6 行）。
    ⚠️ 此结论**推翻了"p 空段会塌缩、必须用 div"的旧说法**（含本文件 2026-11-03 早前的记录与
    探针书 T02.3 的争议）——以本次单变量探针为准：**别再为"p vs div"纠结，任何一种都行**。
  - **`margin-top` 大间距：挂 p 或挂 div 都生效**（P05/P07 均渲染出 5em 间距块），且与空段行数
    **叠加**（P06/P08 = 6 行 + 一块 margin 间距）。想要"明显的大留白"（如《大道》版权页 8em），
    **margin-top 是主要杠杆**，空段只是微调行数。
  - **✅ 前导空段也正常渲染（P09–P11 探针实证）**：章节文件最开头的连续空段（p×20 / div×20 / p×6）
    真机全部原样保留——历史上"32 个前导空段推不动献词"的失败另有原因，不是被裁。
  - **⚠️ 留白量会被元素字号稀释（2026-11-03 实书复刻对照 R01/R02 vs P06/P08 实证）**：
    `margin-top` 的 em 基数是**该元素自身的 font-size**——实书把 5em 挂在 0.85em 的 `.small` 书名行上，
    实际只有裸探针（1em 基数）的 ~85%，视觉上"没增加多少"。**想要大留白：margin-top 数值按目标元素
    字号放大（如 0.85em 元素上写 8–10em），或把 margin 挂到 1em 字号的空段/元素上**；
    包裹 div（.center/.copyright）与多 CSS 文件也可能略有影响（复刻页 < 裸探针，实书 = 复刻页）。
- **⚠️ `hr` + 左右等宽 % 边距做「短居中线」＝实测失败（真机复核 2026-10-05）**。
  真机现象：`hr { margin:1.2em 42% .5em }` 渲染出的短线**贴在右侧**（右对齐观感）——
  即**右侧 % 边距被丢弃、只剩左边距生效**（从左侧 42% 画到右边距，视觉上就是一条居右短线）。
  且 `hr` 自带的默认上下边距压不干净，与前后文字的间距不可控。
  → **不要用 `hr` 做居中/居左的短分隔线。**
- **⚠️ 文本短横线（连续多个 U+2014）＝实测失败（真机复核 2026-10-05 第二轮）**。
  定位虽然可靠（`text-align` 生效），但 App 渲染下相邻 `—` 字形之间**有可见断缝**，
  看起来是一串断开的短线而不是一条线 → 不能当「细横线」用。
- **✅ 短分隔线正解：把线画进透明 PNG**——图片是 App 里必渲染的元素，
  线的位置/长度/粗细全部画死在图里，**零 CSS 布局依赖**：
  - **画布必须比最窄的手机屏还窄**（样板书用 300×20）。⚠️ 2026-11-28 修正旧结论：
    早期推荐的 1400 宽画布会被整体缩到屏宽以下，2px 线缩完不足一像素，屏幕上等于消失；
    画布窄了反而只做轻微放大，线更实。
  - **线粗画 1px、色取 `#8a8a8a`**：1px 已是可控的最细值（2x/3x 屏上就是物理 2~3 像素），
    再细只能靠减淡颜色，不能靠继续减数值。
  - 线长按需（样板书是 208px，居中画 = `x0 = (300−208)/2`）；
  - **线在画布里的水平位置 = 对齐方式**（居中画 = 居中线、x=0 起画 = 居左线）；
    上下透明区 = 留白；
  - PNG 必须在 OPF manifest 注册；引用写 `<img src="images/rule-center.png" alt="短分隔线"/>`。
  - 生成脚本见 `epub/make_images.py`（Pillow，十几行）：建透明 RGBA 画布，
    `ImageDraw.line` 画 1px 线，存 PNG。
- **✅ 通栏分隔线（注文区/广告区与正文分隔）＝裸 `hr` 全宽细线**（《财富自由之路》v8 实测）：
  `hr { border:0; border-top:1px solid #d8d8d8; margin:1.8em 0; }`，注文段前裸 `<hr/>`。
  关键是**宽度取满、不加左右 margin**——微信读书对 hr 左右 margin 处理不对称会画偏；
  通栏线天然"居中"。与上一条不矛盾：hr 能画**通栏**线，不能做**短**居中线。
- **短行/图片定位要把 `text-align` 挂在段落自己的扁平类名上**，不要只挂在父 div 上靠继承
  （引擎对继承支持未验证）。`text-align:center` 本身真机稳定生效（题记页引言/落款已验证）。

### 2b) 注字角标（图片）：点击可弹出注释框（2026-11-01 真机实测 ✅，已推翻旧结论）

**这是目前在微信读书里做「可点击脚注」唯一已验证的路径**——正文插一张「注」字图片角标，
点击即弹出注释框，观感与书城原版书一致，**不需要自己写跳转逻辑**。

```html
正文……<img class="qqreader-footnote" src="../Images/note.png" alt="这里是注释内容"/>继续正文……
```

```css
.qqreader-footnote { width: 1em; margin-left: 0.1em; margin-right: 0.1em; }
/* 注：width:1em 实际被 App 忽略（见下表「尺寸」），留着无害；类名是扁平单类名，符合铁律 1 */
```

写法要点：
- **注文写进图片的 `alt`**（官方书就是这么做的），**不要**再另起一段重复写一遍注文——
  否则弹框之外还会多出一段冗余正文；
- 类名沿用官方书里已有的 `qqreader-footnote`（扁平单类名即可，App 认的是图片本身与 alt）；
- 点击弹框由 App 原生提供，**不必（也不能）靠锚点跳转实现**。

**图标参数（微信读书官方版截图实测 + 上机验证，2026-11-01）**

| 参数 | 官方实测值 |
| --- | --- |
| 背景圆 | 正圆、纯色无渐变、无描边、无阴影 |
| 橙色 | `RGB(220,128,56)`（深内部众数）；用户自绘高清版取了更饱和的 `RGB(231,114,30)` |
| 「注」字 | 白色**粗衬线宋体**，字高约占圆直径 **0.61**，居中、四周留白均匀 |
| 出图 | **必须透明底**：圆外 `alpha=0`；边缘留 ~6px 渐变过渡环并重上纯橙，消除白/灰残边 |
| 尺寸 | 微信读书按**图片原始像素**显示（CSS 宽高被忽略）→ **出图大小就是最终显示大小** |
| 体积 | 用**调色板 PNG**（≤64 色）压到约 1KB（1024px 原图 1.1MB → 48px 仅 1156 字节） |

尺寸怎么选：**48px** 是清晰度与版面的平衡点（比 32px 明显更锐，又不会撑大行间）；
要贴近官方「约 1 字」观感用 32px，担心高分屏发糊可上 64px。**推荐直接用随附的 48px 成品**。

随附成品 `assets/note-badge-48.png`：48×48 透明底、调色板 PNG、1156 字节，
由用户自制高清版加工（透明化处理 + 裁剪缩放 + 调色板压缩）而来，**已上真机确认可弹出注释框**——
复制到 `OEBPS/Images/` 后按上面 HTML 引用即可，通常不必自己画。

**包结构前提（2026-11-25 真机确证：角标齐全但一条都不弹时的真因）**
角标标签、`note.png` 字节、CSS 规则、数量全部正确，真机却完全没有弹注时，
先查**整包结构**，不要先怀疑 UID 缓存或 App 设置：

| 项 | 必须 | 反例（会导致弹注全部不显示） |
| --- | --- | --- |
| OPF / NCX / CSS 位置 | `OEBPS/content.opf` 等，container `full-path="OEBPS/content.opf"` | 散在 ZIP 根目录（`content.opf`、`toc.ncx`、CSS 在根） |
| 章节 XHTML 头 | 每章有 `<!DOCTYPE html>` + `<html xml:lang="zh-CN" lang="zh-CN">` | 只有 XML 声明，无 DOCTYPE / lang |
| OPF 元数据 | `dc:identifier` 用 `urn:uuid:…`，并有 `dcterms:modified` | 裸 UUID、无 `dcterms:modified` |
| manifest / NCX 路径 | 相对 `OEBPS/` 内部，不带 `OEBPS/` 前缀；章内 CSS 用 `../` | manifest 带 `OEBPS/`、章内用 `../../` |

实测：《每周工作4小时》72 个角标内容完全正确，仅因上述包装差异全书不弹；
把 OPF/NCX/CSS 移入 `OEBPS/`、44 章补 DOCTYPE+lang、UID 换 `urn:uuid:` 并补
`dcterms:modified` 后（正文逐字节未动），用户真机弹注恢复。同一批 94 个有弹注的
EPUB3 中，只有该书及其备份是 root-OPF 结构。修复按上表四条逐项改写即可：
OPF/NCX/CSS 移入 `OEBPS/` 并同步 container 的 `full-path`、每章补 `<!DOCTYPE html>` 与
`xml:lang`/`lang`、`dc:identifier` 换 `urn:uuid:` 并补 `dcterms:modified`，
用标准库解压-改文本-重打包就能完成，原脚本未随本仓库发布。

### 3) 其他高频项

| 需求 | 写法 | 备注 |
| --- | --- | --- |
| 字号 | `font-size:1.2em` | em/rem/%/pt 生效；**px 无效** |
| 居中 | `text-align:center` | 生效（`text-indent` 不生效，别指望） |
| 颜色 / 背景 / 边框 / 字距 | `color` `background` `border` `letter-spacing` | 全部生效 |
| 表格 | 原生 `<table>` 即可 | 边框/表头/caption/colspan/12 列长表全可用，不必转图片；❌ **但别拿它做两列对齐**（见下方「表格的两列对齐」） |
| 代码 | `<pre><code>` | 保留行首空格、行内 code 灰底等宽 |
| 图片尺寸 | 出图时定死像素 | CSS 里的定宽/限宽/定高（60%/200px）**无效** |
| 图片居中 | **块级 `div` 加 `text-align:center`** 即可居中行内 img | `figure` 里的 img 仍靠左（2026-10-11 真机确认：父级继承对 img 生效） |
| 整页背景 | `html` + `body` + `<body class="xx">` **三处都写**，且**单独成 CSS 文件**只挂目标页 | 见下方「整页背景」，**易错项（已犯两次 ❌ / 2026-10-11 真机验证通过 ✅）** |
| 图注位置 | 用**块级** `div` + 扁平类名，别用 `figure/figcaption` | 见下方「图注与 figure」 |
| 硬分页 | 拆成独立 spine 文件 | `page-break-*` / `break-inside` 均无效 |
| 注释 | 短注行内小字夹注；长注放章末 | 角标默认只作视觉标记；**同文件内 `#id` 跳转真机可跳**，跨文件不行——用前先问用户 |
| 黑名单 | `flex` `transform` `text-shadow` `small-caps` CJK 扩展 B 区生僻字 | 无效或变豆腐块 |

**表格的两列对齐不可靠（2026-10-10 真机反馈）**：上面说「表格原生可用」，指的是
边框 / 表头 / caption / colspan 这类**表格自身能力**，不代表窄版心下的对齐布局不塌。
版权页那种出版信息块（左列名 + 右列值）用无边框两列表格（`.cr-tab/.cr-td`）会被**压扁**。
正解：这类信息块改用**纯文字逐行**（每行一条，直接换行），要顶格用 `<div>` 而非 `<p>`
（`p` 会被 App 加首行缩进）。⚠️ 缩进探针只测过 `p`，「div 不吃 App 缩进」是推断、未真机验证；
兜底：真机若仍缩进，换回 `<p>`，整块右移 2 字仍整齐。

**图注与 `figure`（2026-10-11 真机验证通过 ✅）**：微信读书**不认
`figure` / `figcaption` 的块级布局**——`img` 按行内元素靠左排，`figcaption` 的图注会
**顺排到图片右侧同一行**，只有图宽到占满整行时图注才被迫换行（看起来才像「换行居中」）。
窄图问题最明显（实测两张：548px、807px 宽的图注都挤在图片右侧；对照 1200px 宽的图正常）。
推论：表格里「figcaption 文字居中可生效」只在图注**恰好被挤到下一行**时成立，
不能据此认为 figcaption 有块级行为。
正解：图片与图注都用**块级 `div` + 扁平单类名**，别依赖 `figure/figcaption`——

```html
<div class="fig-c fig-t"><img src="images/x.jpg" alt="…"/><div class="cap-t">图九　能量气场</div></div>
```

图注务必用 `div` 而非 `p`：`p` 会被 App 加正文首行缩进，居中文本会整体右偏约 1 字。
✅ **`.fig-c { text-align: center }` 能把行内 img 居中——真机确认**（2026-10-11 用户实测
《经典中医启蒙》：窄图 548px / 807px 与图注均居中正常）。这条修正了本 skill「继承一律
存疑」的旧倾向：**父级 `text-align` 继承对行内 img 有效**，不必再把图居中画进像素、
也不必补白画布。图注与图片各占一行（块级 div 的天然行为），图注不需要额外居中写法
（继承父级即居中，但显式写 `text-align:center` 更稳）。

**图题 / 图注 / 表题 / 表注的统一规矩（2026-11-28，样板书 v1.8.0）**：

| 位置 | 内容 | 类名 | 样式 |
| --- | --- | --- | --- |
| 图片下方第一行 | 图题（`图1.1　版心与页边`）/ 表题 | `.cap-t` | 楷体整串字体栈、`color:#000`、居中、0.9em |
| 图题下方 | 图注（资料来源…）/ 表注 | `.cap-s` | 同上，0.85em |

- **顺序固定：图 → 题 → 注**。注排到题上面属常见笔误，样板书构建脚本里已有断言
  （`cap-t` 必须早于 `cap-s`），别靠人记。
- 题与注都用楷体、都不用灰：灰字在夜间模式会被压成看不清的暗线，而这行是给人读的。
- **表格一律整表出图**：微信读书会把原生 `table` 的列宽压成等分，四列以上必糊；
  出图时画布要窄于最窄手机屏（样板书用的是 720×304、字号 30px），缩到屏宽后仍可读。
  画布**四边不留白**——多余的空白缩到屏宽之后就是表格外的一圈空气，没有任何用处。
  表题、表注与图题、图注同一套规矩。

**整页背景（易错项，已犯两次 ❌）**：给某一页铺底色（如版权页主题色）时，
**作用域**与**真机可生效**必须一次同时满足：

1. **挂层级**：`html` + `body` + `<body class="xx">`（扁平单类名）**三处都写**。
   - ❌ **错误示范（本书 v17）**：把背景挂在内容块 `div` 上 → div 背景只覆盖元素盒，
     内容结束后到屏幕底之间的空白露出阅读器画布白底，**页面填不满**。
   - 标准引擎里 `body` 背景会传播到 canvas；元素选择器不放心时用 `body.class` 兜。
2. **隔离**：**必须单独成一份 CSS 文件**（如 `colophon.css`），只让目标页
   `<link>` 它，并在 OPF manifest 登记。
   - ❌ 别写进全页共用的 `style.css`——那会让**全书每一页**都染上底色。
3. **兜底**：内容块也给同色背景 + `min-height`（≈一屏，按 30em 屏高假设），
   防真机 body 级被 App 容器接管时露白。
4. **✅ 真机已验证可行（2026-10-11，《财富自由之路》版权页主题色底实测）**：
   上面这套「`html` + `body` + `body.class` 三处 + 内容块同色 & `min-height`」在
   微信读书 App 上**确实能铺满整页，App 没有接管 body 背景**（用户真机确认）。
   回头看两次前科：《薄世宁》与《经典中医启蒙》失败的那次**都只挂了内容块 `div`、
   没写 `html`/`body`**——**失败原因是挂载层级不够，不是「App 接管」**。
   结论：**三处都写 = 有效；只挂内容块 = 露白**。交付时仍可提一句「真机看一眼」，
   但不必再当作「风险未知」来免责。

```css
/* colophon.css —— 只挂版权页；四层同色，内容块留 min-height 兜底 */
html   { background: #FDEEED; }   /* 主题色 10% 水洗，取自封面 #E9564E */
body   { background: #FDEEED; }
.cip-page { background: #FDEEED; }              /* <body class="cip-page"> */
.copyright { background: #FDEEED; min-height: 30em; }
```

### 3.1) 标题装饰线 / 版权页 CIP 版式 / 题记 / 专栏（2026-11-28，对齐《大道》）

**标题带装饰线**（前言、后记、节）：线的颜色与标题同色，线一律用 `border-bottom`——
伪元素真机不认，`hr` 的左右边距会被处理成不对称，图片线只能做短横做不了通栏。

```css
.pn-title { text-align: left; color: #8a3b2e; border-bottom: 1px solid #8a3b2e;
            padding-bottom: 0.18em; margin: 0.6em 0 1em; }
.sec      { font-size: 1.45em; text-align: left; letter-spacing: 0.08em; color: #8a3b2e;
            border-bottom: 1px solid #8a3b2e; padding-bottom: 0.3em; margin: 0 0 1em; }
.sub      { font-size: 1.16em; color: #8a3b2e; margin: 1.7em 0 0.7em; }
```

- 节标题改居左后与正文同页，顶部留白取 0；**小节不加线**（一页两条通栏线会打架），
  只跟章标题同色，靠字号降一档分层级。
- 官方类名照旧叠加（`secondTitle` / `thirdTitle`）：字号可能被锁回官方档位，
  但颜色、对齐、边框、外边距、字距仍生效——装饰线不依赖字号。

**版权页 CIP 版式**（照《大道》那本的做法）：

- 首行就是 `图书在版编目（CIP）数据`（加粗），**不另设「版权信息」标题**；
  末尾一条 `hr.cpy-hr` + `版权所有・侵权必究`，与正文其余部分无关。
- **每行一个 `div.cr-line { font-size: 0.9em; margin: 0 }`**：`div` 不吃 App 的首行缩进，
  `margin: 0` 让各行紧贴成一块。**别图省事复用 `.flat`**——它是章扉页下推空段用的
  0.5em 间距，会把 CIP 的每一行都撑开。
- 书名行前面拉 8em：`.cr-push { font-size: 1em; margin: 8em 0 0 }`。em 的基数是
  **元素自身字号**，挂在 0.9em 的行上，8em 只剩 7.2em，留白位置会漂。
- 字段靠**全角空格**对齐（`著　　者：`、`开　　本：787mm×1092mm　1/16`）；
  半角空格既对不齐，还会被「盘古之白」检查拦下。
- **不要在外面再包一层 div**：margin 会穿透到包装层，8em 留白整体上移或失效，
  这类「留白突然不对」的返工已发生过两次。底色靠 `html`/`body`/`body.class` 三处，与外壳无关。

**题记页**：`.epigraph` 里先放 N 个 `.ep-sp` 空段把内容压到页面中部，再依次是
`.ep-quote`（楷体、居中、1.15em）、`img.ep-rule`、`.ep-name`（楷体、加粗、居中）。
引文与署名用 **`div` 而非 `p`**（`p` 会被首行缩进顶偏，居中行整体右移约两字）；
横线图必须 `display:block; margin:0.8em auto 0`——行内 img 的垂直 margin 真机不生效。

**专栏框**：外框 `border: 1px` + 标题 `border-bottom: 1px`，两者与章标题同色。
框内正文仍用 `p`，保留 App 的首行缩进，与外框外保持一致；标题用 `div`，避开缩进。

## 三、出书前自检清单

- [ ] **标题（h1/h2/h3）直属 `<body>`，外层没有任何块级包装 div**——包装层会让两行标题间距放大约 2 倍且 CSS 收不回来（2026-11-16 真机探针书实证）；扉页留白用标题自身 `margin`（不影响行距）
- [ ] 样式全是扁平单类名，**没有任何内联 `style` 属性**
- [ ] `font-family` / `color` 等 CSS 声明**冒号后都留了空格**（写了 `font-family:"…"` 无空格会被微信读书解析器**整条丢弃** → 楷体回退黑体，静默失败；2026-11-01 真机验证。**随附 `weread-safe.css` 已正确；本文件 §1/§2 配方此前漏空格已于同日修正**）
- [ ] 封面要上架书架显示：整包 **EPUB3**（`package version="3.0"` + 封面 `<item properties="cover-image">` + 合规 `nav.xhtml` 让 `spine` 的 `toc` 指向它）；EPUB2 仅靠 `<meta name="cover">` 不稳，书架封面常不显示（2026-11-01 真机验证）
- [ ] **ZIP 条目顺序**：`mimetype` 第一且未压缩，紧接 `META-INF/container.xml` / `OEBPS/content.opf`（其余按路径排序）；**禁止把 container/OPF 丢到包尾**——外层书架正常但**分组卡片封面格空白**（2026-11-18 真机确认，重排即修好，见 §一.2）
- [ ] 想让导入书被书城识别（推荐值 / 蓝色作者）：`dc:title` / `dc:creator` 照抄书城对应书籍信息的书名与作者名（作者只写姓名，去掉 `[美]` 等前缀与「著/译」），译者放 `dc:contributor`；书城有多个同名条目且仍不关联时，只换封面为详情页那张；见 §六
- [ ] CSS 里没有 `text-indent` / `line-height` / `px` 字号 / 单一字体名依赖
- [ ] 空行/垂直留白：空段占行（p 或 div 均可、文件中部/开头均渲染，真机等效）+ `margin-top` 加大块间距，
      两者可叠加；**margin-top 的 em 基数是元素自身 font-size**，挂在小字号（如 .small 0.85em）元素上
      留白会同比缩水，数值要相应放大（2026-11-03 真机探针×11 + 实书复刻对照实证，见 §2.1）
- [ ] 图片尺寸按目标版心定死像素；**居中用块级 `div` + `text-align:center`**（真机确认可行，不必画进图片）
- [ ] 若某页需要整页底色：背景挂在 **`html`/`body`/`body.class`** 三处 + **单独 CSS 文件**只挂该页
      （别挂内容块 div、别写进共用 style.css）——**2026-10-11 真机验证铺满整页 ✅**
- [ ] 图注没有用 `figure/figcaption`，而是块级 `div` + 扁平类名（图注不加粗，除非原书如此）
- [ ] 需要硬分页处已拆成独立 spine 文件（nav.xhtml 不要放进 spine）
- [ ] 脚注若要「点击弹注释框」：用**图片角标**方案（`<img class="qqreader-footnote">` + 注文入 `alt`，见 §2b，
      **2026-11-01 真机实测可用**）；不要用 `epub:type` 弹注（未真机验证）。
      若改用锚点跳转，确认是**同文件内 `#id`**（跨文件点不动）
- [ ] 表格保留原生 HTML
- [ ] 全稿无 `flex` / `transform` / `text-shadow` / `small-caps` / 扩展 B 区生僻字
- [ ] 版权页每行是 `div.cr-line{margin:0}`，字段用**全角空格**对齐，且**没有**外套包装 div
- [ ] 短分隔线用的是**画进透明 PNG 的图片线**（`hr` + % 边距、连续 `—` 字符均已真机证伪）
- [ ] 标点符号已对照原书**逐字核对**：全角 `／`(U+FF0F) ≠ 半角 `/`(U+002F)（CIP 著录行用半角）、
  间隔号 `·`(U+00B7) 左右间距不足时改用全宽 `・`(U+30FB)，间隔号/破折号/省略号是重灾区
- [ ] 交付前用样板书同款方式复核：把成品导入微信读书，逐屏确认（或直接引用本 skill 的规则做静态检查）

## 四、随附资产

- `assets/weread-safe.css`：一份已验证的扁平单类名 CSS 模板，转 EPUB 时可直接套用/改写。
- `assets/note-badge-48.png`：**已上真机验证的「注」字角标**（48×48 透明底调色板 PNG，1156 字节）。
  配 §2b 的 `<img class="qqreader-footnote" alt="注文…">` 使用，**点击可弹出注释框**（2026-11-01 实测）。
  直接复制进 `OEBPS/Images/` 即可，通常不必重新绘制；需要别的尺寸（32/64px）再另行缩放。
- `references/bookstore-matching.md`：**导入书关联书城条目的完整 SOP**（书城字段查询 URL、三轮真机证据、
  已排除项、排查清单），§六 是它的摘要版。
- **样板书（自测 / 交付前对照用）**：`epub/weread-epub-style-sample-1.0.epub`
  —— 4 章 / 22 个 xhtml / 约 1.25 万字，含书名页、作者简介、内容简介、版权页（CIP 版式）、
  题记、前言、章扉页、节、小节、引文两式、图题与图注、表（截图表）、专栏框、弹注、
  通栏线与短分隔线、落款、后记。
- **样板书源码**：`epub/src/`（mimetype + META-INF + OEBPS，纯文本，可直接对比写法）、
  `epub/build_sample.py`（装配 + 断言 + 打包，标准库，无依赖）、
  `epub/make_images.py`（一次性出图脚本，产物已入库）。
  重建：`python3 epub/build_sample.py --sync-css`。
- 仓库（规范、样板书、模板同一处）：https://github.com/ShannonChenCHN/weread-epub-style

**样板书要素地图**（要抄哪种版式，直接看对应文件，别从零写）：

| 要素 | 文件 | 用到的类 / 写法 |
| --- | --- | --- |
| 封面 | `cover.xhtml` | `.cover-c` 包一张 1000×1500 的 JPG（图上只放书名、署名、免责小字） |
| 书名页 | `titlepage.xhtml` | `.t-name` `.t-sub` `.t-author` `.t-pub` `.t-note` |
| 作者简介 / 内容简介 | `author.xhtml` `intro.xhtml` | `h2.front-h` + 官方类 `secondTitle`（宋体标题）+ `.bio-p` |
| 版权页（CIP 版式 + 整页底色） | `copyright.xhtml` + `cip-page.css` | `.cip-head` + `.cr-line`（每行一个 div、`margin:0`）+ `.cr-gap` + `.cr-push`（8em 留白）+ `.cpy-hr`；**无标题**，首行直接是编目行 |
| 题记页 | `epigraph.xhtml` | `.epigraph` + 9 个 `.ep-sp` 空段 + `.ep-quote`（楷体/居中/1.15em）+ `img.ep-rule` + `.ep-name` |
| 章扉页（两行标题，整页同色） | `ch01.xhtml`–`ch04.xhtml` | `h1.firstTitle` + `.chap-front`（色 `#8a3b2e`）+ `.ch-num` + 4 个 `.flat` 空段下推 |
| 节 / 小节 | 各 `chNN-sN.xhtml` | `h2.sec` + `secondTitle`（1.45em、主题色、下方同色 1px 通栏装饰线）/ `h3.sub` + `thirdTitle`（1.16em、同色，**不带序号**） |
| 前言 / 后记 | `preface.xhtml` `houji.xhtml` | `h1.pn-title.firstTitle`（居左 + 同色装饰线）+ 末尾 `.sign`（楷体署名，后记只署名） |
| 专栏框 | `ch01-s3.xhtml` | `.col-box`（1px 同色外框）+ `.col-h`（标题，`border-bottom` 当装饰线）+ `.col-p` |
| 引文两式 | `ch02-s2.xhtml` | `.quote-kai` / `.quote-kai-bq` + `.quote-src`（楷体、与引文同棕色） |
| 图题 / 图注 | `ch01-s2.xhtml` `ch03-s1.xhtml` | `.fig-c` + `.cap-t`（图题，楷体黑字居中）+ `.cap-s`（图注，同款再小一号） |
| 表（整表出图） | `ch03-s1.xhtml` | `.fig-c` + `fig-table.png`（720×304，四边零留白）+ `.cap-t`（表题）+ `.cap-s`（表注，前缀只写「注：」） |
| 弹注角标 | `ch01-s3.xhtml` `ch03-s2.xhtml` | `img.qqreader-footnote` + 注文入 `alt` |
| 通栏线 / 短分隔线 | `ch03-s2.xhtml` | 裸 `hr`（1px 浅灰）/ `.rule-c` + `rule-center.png`（画布 300×20、线 1px） |
| 落款 | `preface.xhtml` `houji.xhtml` | `.sign` + `.sign-date`（均楷体） |

## 五、使用方式示例

用户说「把这本书转成 EPUB，按微信读书规范来，引文要楷体棕色那种」→
直接套用本 skill 的规则生成 CSS（引用 `assets/weread-safe.css`），
并在交付前过一遍第三节清单，向用户说明"样式已按微信读书实测评级处理"。

用户若**指着样板书里的某处效果**来提要求（例如「像样板书第二章那种引文」），
同样按本 skill 执行——样板书只是「验收标准」的锚点，**配方已在本文件第二节备好，不必回头去解析那个 EPUB**：

| 用户可能怎么说 | 对应配方（本文第二节） |
| --- | --- |
| 「引文要样板书里那种字体 / 楷体棕色」 | `.quote-kai`（整串字体栈 + `color:brown`） |
| 「引用块要那个左灰竖线」 | `.bq`（或叠加 `.quote-kai-bq`） |
| 「首行缩进 / 行距怎么调」 | 不写 CSS，交给 App 全局设置 |
| 「加注字角标 / 点注弹出注释框 / 脚注」 | §2b：`<img class="qqreader-footnote" alt="注文…">` + `assets/note-badge-48.png` |
| 「章扉页 / 版权页 / 落款怎么排」 | `assets/weread-safe.css` 里的 `.chap-front` / `.cr-*` / `.sign*` |
| 「标题要带那条装饰线 / 标题要主题色」 | `.pn-title`（前言后记）、`.sec`（节）、`.sub`（小节），见 §3.1 |
| 「加个题记页 / 卷首语」 | `.epigraph` + `.ep-sp` + `.ep-quote` + `.ep-name`，见 §3.1 |
| 「加个专栏框」 | `.col-box` + `.col-h` + `.col-p`，见 §3.1 |

若用户对效果存疑，提示他：把样板书导入微信读书，翻到第二章 §二 看引文、第三章 §二 看两种线，
再与本次成品对照即可确认。

## 六、导入书被微信读书「识别到原书」（元数据，2026-11-10 / 11-25 真机确证）

**一句话规则：微信读书书城里对应那本书的书名、作者名怎么写，EPUB 的 `dc:title` / `dc:creator` 就怎么写，别自己另编。**

- 书名：**逐字一致**（中文书常是全角冒号 U+FF1A，别写成半角 `:`）。
- 作者名：**只写姓名本身**。`[美]` 这类国别标注、「著 / 译」、英文名、括号都不是名字，
  不要写进 `dc:creator`；译者另放 `<dc:contributor opf:role="trl">杨培雷</dc:contributor>`，
  原署名保留在正文书名页 / CIP 页。
- 默认只改 OPF 元数据：正文、CSS、spine、ISBN、UID 不用动，也不必伪造书城 `bookId`。
  关联只叠加推荐值 / 点评等社交数据，不替换正文。
- **同名条目例外（2026-11-25 真机确证）**：书城有两个**完全同名**条目时，上面全对齐仍可能
  「无推荐值 + 作者灰」完全不关联；此时**只换封面图**为与目标条目详情页相同的封面，立刻关联。
  封面取详情页 `<img class="wr_bookCover_img" src="…">`，别猜 `s_<id>.jpg` 缩略图 URL（可能是别的书）。

**判据**：启动页出现「微信读书推荐值 X%」＝已关联书城条目；作者蓝色可点＝作者名也对。
改在构建主线里、留上一版回滚点、逐文件确认变化范围，删书架旧书再重导。

**小坑（有真机证据，别删）**：书城书籍信息页把作者显示为「[美] 辜朝明」，但前缀只是展示标注；
照抄带前缀的字面值（v59）推荐值能出现、作者却灰色不可点，写「辜朝明」（v60）才双赢。
完整 SOP、书城查询 URL、三轮作者名证据与同名条目封面探针见 `references/bookstore-matching.md`。

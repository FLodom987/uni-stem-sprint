# 前端组件契约（改动前必读）

这份文件是 3.0 视觉重做的**唯一硬约束清单**。视图层与逻辑层已彻底分开：
你只编辑 `assets/theme.css` 一个文件；`assets/app.js`、`assets/skeleton.html`、`scripts/*` 一律不要动。

## 一、怎么跑起来看效果

```bash
# 1. 重新构建（把 CSS / 逻辑 / 主题引导内联注入，产物是单文件 HTML）
python scripts/build.py --topics topics/ --out out/ --title "复习总览"

# 2. 生成错题本页（学习页与总览页的「错题本」入口指向 wrongbook.html）
python scripts/wrongbook.py --topics topics/ --out out/ --title "错题本"

# 3. 离线自检（不打开浏览器）
python scripts/smoke.py --out out/

# 4. 直接双击 out/index.html 进总览，或从任一页顶栏互相跳转
```

`build.py` 读 `assets/skeleton.html`，把 `theme.css` 注入 `__STYLE__`、`app.js` 注入 `__APP_JS__`、
`theme-boot.js` 注入 `__THEME_JS__`。**改 CSS 不需要碰任何 HTML 或 JS**；产物仍是可单独拷走的单文件。
`index.html` / `wrongbook.html` / 知识点页同处 `out/` 目录，顶栏导航用相对链接互跳。

## 二、必须兑现的 DOM 钩子（id）

逻辑层 `app.js` 用 `getElementById` 抓这些节点，**缺一个对应功能就静默失效**。改结构可以搬位置、套容器，但 id 必须保留、且全局唯一。

| id | 作用 | 谁写它 |
|---|---|---|
| `kp-data` | `<script type="application/json">` 容器，注入知识点 JSON | build.py |
| `app` | 正文区块、题目、闪卡、错题本、进度管理的挂载点 | app.js |
| `hd-course` | 课程名胶囊 | app.js |
| `hd-title` | 主标题 `<h1>` | app.js |
| `hd-line` | 一句话说明 `<p>` | app.js |
| `hd-pre` | 前置知识 `<p>` | app.js |
| `ft-info` | 页脚信息 | app.js |
| `pg-fill` | 顶栏进度条的填充条（宽度由 JS 设 `%`） | app.js |
| `pg-stat` | 顶栏掌握度文字 | app.js |
| `warn-slot` | localStorage 不可用时的提示插入点 | app.js |

### 属性钩子（不是 id，同样不能改）

| 钩子 | 位置 | 作用 |
|---|---|---|
| `[data-theme-toggle]` | 三个页面顶栏各一个按钮 | 点击在「自动 → 深色 → 浅色 → 自动」循环；按钮文案、`title`、`data-mode` 由主题脚本写入 |
| `data-theme` | `<html>` 根元素 | `dark` / `light` / 属性不存在（跟随系统）。三档配色靠它切换 |

`theme-boot.js` 在 `<head>` 里最靠前执行，先落 `data-theme` 再应用样式，避免首屏闪白；偏好存
`localStorage['kp:theme']`，`file://` 下存储不可用时只影响跨页记忆，本页切换照常。
切换时它派发 `kp:themechange`，`app.js` 收到后重读 `--viz-*` 并重绘画布与图例。

### 页面互跳入口

- 知识点页顶栏：`← 总览`（`index.html`）、`错题本`（`wrongbook.html`）、主题按钮
- 总览页顶栏：`错题本 →`、主题按钮；KPI「待复习错题」数字也是错题本链接
- 错题本页顶栏：`← 总览`、打印 / 导出 / 导入 / 主题按钮

`smoke.py` 逐页检查这些链接是否存在。三者是同一套产物，缺少 `wrongbook.html` 时链接会 404，
所以构建顺序固定为 `build.py` → `wrongbook.py` → `smoke.py`。

## 三、必须保留的状态 class

判题、翻卡、反馈靠 class 切换，**类名不能改**：

| class | 出现位置 | 含义 |
|---|---|---|
| `.opt` / `.opt.right` / `.opt.wrong` / `.opt.dim` | 选择题按钮 | 判题后的正确/错误/淡化 |
| `.explain` / `.explain.ok` / `.explain.bad` | 解析框 | 对/错两态 |
| `.fc` / `.fc.flip` / `.fc-f` / `.fc-b` / `.fc-c` | 闪卡 | 翻转（用 opacity 切换，**不要用 3D transform**） |
| `.callout.tip` / `.callout.warn` / `.callout.trap` | 提示框 | 三态配色 |
| `.bar` / `.bar-fill` / `.bar-track` | 顶栏进度条 | — |
| `.fail` / `.warn-tip` / `.badge` / `.known-box` / `.io` | 各类状态块 | — |

**两个已知的坑，别踩**：
1. 闪卡正反面用 `grid` 叠在同一格 + `opacity` 切换。换成 `backface-visibility` 的 3D 翻转会把含公式 span、`<strong>` 的卡片文本拆成一堆并列 flex 项，显示成竖排乱码。
2. 公式里的 `<` 必须写 `&lt;`（内容侧约束），KaTeX 中文标签放公式外的 `.flab` 而不是 `\text{}`。

## 四、占位符协议（build.py 使用，别在 CSS 里用这些字符串）

`__KP_TITLE__`、`__KP_JSON__`、`__STYLE__`、`__APP_JS__`、`__THEME_JS__`、`{{KATEX_BASE}}`，
索引页另有 `__INDEX_TITLE__`、`__INDEX_JSON__`、`__THEME_JS__`，
错题本页另有 `__WB_TITLE__`、`__WB_JSON__`、`__THEME_JS__`。
`build.py` 与 `wrongbook.py` 都从 `assets/theme-boot.js` 取同一份脚本填入 `__THEME_JS__`；
`smoke.py` 会检查产物里是否有残留。

## 五、数据 → 组件映射（`sections` 的 type → 渲染出的容器）

| type | 渲染容器 | 你会用到的 class |
|---|---|---|
| `text` | `section.card.plain` | `p/ul/ol/code/blockquote` |
| `formula` | `section.card` | `.formula` `.fnote` |
| `symbols` | `section.card` | `table.sym` `.tblwrap` |
| `analogy` | `div.analogy` | `.analogy .ah` |
| `aside` | `div.aside` | `.aside .ah` |
| `list` | `section.card` | `ul/ol` |
| `callout` | `div.callout.<kind>` | `.callout .ct` |
| `code` | `section.card` | `pre` `code` |
| `visual` | `section.card` | `.viz-head` `.viz-title` `canvas` `.ctrls` `.ctrl` `.ctrl-top` `.ctrl-lab` `.ctrl-val` `.legend` `.viz-note` |
| `quiz` | `section.card` | `.q` `.q-text` `.opts` `.opt` `.fill-row` `.btn` `.explain` |
| `flashcards` | `section.card` | `.grid` `.fc*` `.fc-btns` |
| 错题本 / 进度管理 | `section.card` | `.row-btns` `.known-box` `.io` |

完整字段见 `schema/topic.schema.md`，示例见 `examples/derivative-of-sine.json`。

## 六、可以自由改的（前端地盘）

- 所有 CSS 变量（`--brand`、`--ok`、圆角、间距……）与配色方案
- 字体栈、字号、行高、卡片边框/阴影、布局（单栏 / 双栏 / 侧边目录）
- 组件 class 的**样式值**（类名本身别改），含顶栏的 `.nav` / `.nav-btn` / `.bar-title` / `.bar-stat`
- 深浅三档配色的具体色值（`:root` 浅色、`[data-theme="dark"]` 深色、`prefers-color-scheme` 跟随系统）
- 动效（须包在 `@media (prefers-reduced-motion: no-preference)` 内）
- 响应式断点、打印样式
- 页头结构（保留上述 id 的前提下增删装饰元素）
- 内联 SVG 图标/装饰

## 七、不能碰的（冻结区）

- `assets/app.js`：判题、闪卡翻转、canvas 绘图、localStorage、`boot()` 六块容错
- `assets/theme-boot.js`：三档主题切换与跨页记忆，三页共用同一份
- `assets/skeleton.html`：所有 DOM 钩子 id、顶栏导航链接与占位符
- `scripts/*`：构建、自检、题库、速查表逻辑；`scripts/smoke.py` 同时校验导航入口与主题切换
- 任何外部运行时依赖：**不引入 UI 框架、外部字体、外链图片**。唯一外部资源是 KaTeX，且已有 CDN / 本地 vendor / 降级显示源码三条退路
- 求值入口 `expr` 只允许内容作者写入，页面不得开放「用户输入公式并执行」

## 八、画布配色怎么换

`app.js` 里曲线/坐标轴颜色已改为读 CSS 变量（这是相对 2.1.3 的唯一逻辑改动，向后兼容）：

| 变量 | 用途 | 默认 |
|---|---|---|
| `--viz-1` ~ `--viz-4` | 第 1~4 条曲线的顺序取色 | 蓝/青/橙/灰 |
| `--viz-grid` | 网格线 | 浅灰 |
| `--viz-axis` | 坐标轴 | 中灰 |
| `--viz-tick` | 刻度文字 | 灰 |
| `--viz-error` | custom 绘图报错文字 | 红 |

只要 JSON 的 `series` 不写死 `color`，换主题时画布会自动跟随；写了 `color` 则以 JSON 为准（兼容旧内容）。
点顶栏主题按钮时 `app.js` 会重读变量并立即重绘，所以深色下曲线、网格、刻度、图例都跟着换。
`references/viz-recipes.md` 里的配方仍带 2.1.3 的旧色值示例，换主题时需同步替换（已在交付说明里列为待办）。

## 九、验收自查

- [ ] 改 `theme.css` → 重新 `build.py` → 产物无 `__STYLE__` 残留
- [ ] `smoke.py` 全部检查通过
- [ ] 双击产物：公式渲染、滑块拖动、判题、翻卡、进度条、导出/导入都正常
- [ ] 断网打开：除公式排版外一切可用
- [ ] 三个页面顶栏都能互相跳到总览 / 错题本，`wrongbook.py` 已跑过、链接不 404
- [ ] 点主题按钮能循环三档，深色下正文、卡片、画布曲线都换色且无闪白
- [ ] 375/390px 宽度无横向溢出；系统关闭动效后功能不减
- [ ] 打印预览里按钮/滑块/顶栏导航隐藏、卡片不被切断
- [ ] 深浅两套主题下 `--viz-*` 与正文对比度都够

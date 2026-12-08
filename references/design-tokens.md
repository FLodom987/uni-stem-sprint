# 设计变量清单

`assets/theme.css` 顶部 `:root` 是浅色一档，`[data-theme="dark"]` 与
`@media (prefers-color-scheme: dark)` 是深色一档。组件样式全部引用变量，改色只改这三段。

三档由 `<html>` 上的 `data-theme` 决定：`dark` / `light` / 无属性（跟随系统）。
顶栏按钮负责切换，脚本见 `assets/theme-boot.js`，契约见 `component-contract.md`。

## 表面与文字

| 变量 | 用途 | 浅色 | 深色 |
|---|---|---|---|
| `--bg` | 页面底色（旧书页暖黄 / 闭馆深褐） | `#EFE6CE` | `#1B1A16` |
| `--surface` | 卡片底面 | `#FBF6E9` | `#26241E` |
| `--surface-2` | 次级表面（表头、滑块卡、代码块） | `#F2E9D4` | `#302C24` |
| `--ink` | 正文 | `#2C2820` | `#F1E8D4` |
| `--ink-2` | 次要说明 | `#6B614C` | `#B9AD93` |
| `--line` | 分隔线 / 边框 | `#D6C8AC` | `#494232` |

## 品牌与语义色

| 变量 | 用途 | 浅色 | 深色 |
|---|---|---|---|
| `--brand` | 主强调（标题竖条、按钮、主曲线） | `#2E4A5C` | `#A7C8D8` |
| `--brand-soft` | 主色浅底（课程胶囊、悬停） | `#DCE6E9` | `#2B3A3E` |
| `--ok` / `--ok-soft` | 答对、tip 提示 | `#3E6647` / `#E4EBDC` | `#9CC08A` / `#2A3527` |
| `--bad` / `--bad-soft` | 答错、易错陷阱 trap | `#9A3A2B` / `#F5E2DA` | `#E39A88` / `#3A2A25` |
| `--warn` / `--warn-soft` | 提醒 warn、存储不可用提示 | `#86621F` / `#F3E9CE` | `#E2C176` / `#3A3222` |
| `--mark` / `--mark-soft` | 荧光笔：只用于进度与选中 | `#E3BE46` / `#F6E7B4` | `#D8B253` / `#4A3E22` |

## 可视化（画布由 app.js 读取，见 component-contract.md 第八节）

| 变量 | 用途 | 浅色 | 深色 |
|---|---|---|---|
| `--viz-1` | 第 1 条曲线（function-plot 默认） | `#2E4A5C` | `#9FC4D8` |
| `--viz-2` | 第 2 条曲线（parametric 默认） | `#9A3A2B` | `#E2917F` |
| `--viz-3` | 第 3 条曲线 / 类比区竖条 | `#AE7C2C` | `#E0B563` |
| `--viz-4` | 第 4 条曲线 / 矢量场默认 | `#6B614C` | `#ADA086` |
| `--viz-grid` | 网格线 | `#E1D4B8` | `#3A342A` |
| `--viz-axis` | 坐标轴 | `#9C8D70` | `#6F6450` |
| `--viz-tick` | 刻度文字 | `#796C54` | `#ADA086` |
| `--viz-error` | custom 绘图报错文字 | `#9A3A2B` | `#E2917F` |

## 质感与字体

| 变量 | 用途 | 浅色 | 深色 |
|---|---|---|---|
| `--grain` | 卡片上的斜向纸纹 | `rgba(120,96,50,.035)` | `rgba(240,225,190,.022)` |
| `--rule` | 横格纸的格线、进度槽 | `rgba(120,96,50,.075)` | `rgba(240,225,190,.05)` |
| `--shadow` | 卡片投影 | `0 1px 0 rgba(74,58,32,.10), 0 6px 18px -12px rgba(74,58,32,.35)` | `0 1px 0 rgba(0,0,0,.35), 0 8px 22px -14px rgba(0,0,0,.8)` |

| 变量 | 字体栈 | 用途 |
|---|---|---|
| `--font-ui` | 系统 UI 栈（`Segoe UI` / `PingFang SC` / `Microsoft YaHei`） | 正文、按钮 |
| `--font-print` | `Songti SC` / `STSong` / `Noto Serif CJK SC` / `SimSun` | 标题、卡片标题、闪卡 |
| `--font-mono` | `SFMono-Regular` / `Consolas` / `Courier New` | 数字、标签、代码 |

`--radius: 3px`、`--radius-sm: 2px`：纸片感的窄圆角。

## 约束

- 新增变量随意，但**不要删除或改名**上表中的 `--viz-*`，`app.js` 会读它们；缺变量会回落到 app.js 内的默认值，等于丢了主题适配。
- **深浅两档必须同时给全同一组变量**。只写浅色会让深色下漏出浅色残值（例如卡片白底亮字）。
- 语义色（ok/bad/warn）在深浅两档都要保证正文级对比度；判题状态靠颜色 + 边框 + 符号三重区分，不只靠色相（照顾色觉障碍）。
- 所有动效包在 `@media (prefers-reduced-motion: no-preference)` 里；系统关闭动效时页面必须完全静止且功能不减。
- 打印样式 `@media print` 里隐藏 `.btn`、`.ctrl`、`.nav`、`.nav-btn`，`section.card` 设 `break-inside:avoid`，并强制 `color-scheme: light`。
- 不引入外部字体与 UI 框架；字体用系统栈。

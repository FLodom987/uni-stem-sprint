# 3.0 前端设计脚手架（突击复习 · 面向学生）

这是 `uni-stem-study-page` 的 **3.0 重定位脚手架**：把可复用资产从 2.1.3 抽出来、按层拆好，交给你重新设计视觉骨架。产品的服务对象也从「作者自用」变为「学生考前突击复习」。

> 这一包是**前端视觉与交互的交付底座**，不是可直接安装的成品 Skill。
> 逻辑层与视觉层均已可用，三页统一为「纸墨」主题；内容层与 `SKILL.md` 的 3.0 重写尚未动工。
> 完整交付边界、未覆盖范围、待决问题见 **`HANDOFF.md`**。

## 你只需要碰一个文件

```
assets/theme.css        ← 你的地盘，整体替换即可
```

改完后运行下面三条命令，产物是单文件 HTML，双击就能看：

```bash
python scripts/build.py --topics topics/ --out out/ --title "复习总览"
python scripts/wrongbook.py --topics topics/ --out out/ --title "错题本"
python scripts/smoke.py --out out/
```

`build.py` 把 `theme.css` 注入 `__STYLE__`、`app.js` 注入 `__APP_JS__`、
`theme-boot.js` 注入 `__THEME_JS__`，所以**改样式不需要碰任何 HTML 或 JS**。
示例页面 `topics/derivative-of-sine.json` 已可直接构建。三个产物同处 `out/`，顶栏可互相跳转。

## 分层是怎么分的

| 层 | 文件 | 归属 | 说明 |
|---|---|---|---|
| 视图层 | `assets/theme.css` | **你自由设计** | 全部 CSS 变量、组件样式、三档主题配色、响应式、动效、打印 |
| 契约线 | `references/component-contract.md` | 双方遵守 | DOM 钩子 id、状态 class、属性钩子、占位符、JSON 协议 |
| 逻辑层 | `assets/app.js` | 冻结，勿改 | 文本渲染、判题、闪卡、canvas 绘图、进度存储、模块容错 |
| 主题层 | `assets/theme-boot.js` | 冻结，勿改 | 三档主题切换、跨页记忆、首屏防闪；三页共用同一份 |
| DOM 骨架 | `assets/skeleton.html` | 冻结，勿改 | 结构 + 占位符 + 顶栏导航（无角色容器） |
| 数据层 | `topics/*.json` / `schema/` | 内容作者 | 字段见 `schema/topic.schema.md` |
| 构建层 | `scripts/*.py` | 冻结，勿改 | build / smoke / coverage / 错题本 / 押题卷 / 速查表 |

**动手前请先读 `references/component-contract.md`**，那里列了所有不能动的 id 与 class。
变量清单见 `references/design-tokens.md`；`references/viz-recipes.md` 是滑块演示图的画法配方。

## 目录

```
cram-review-3.0-scaffold/
├── README.md                     ← 本文件（你从这里开始）
├── HANDOFF.md                     ← 交付说明 / 未覆盖 / 待决项 / 回滚
├── assets/
│   ├── theme.css                  ★ 你改这个文件
│   ├── app.js                     冻结逻辑层
│   ├── theme-boot.js              主题切换（三页共用）
│   ├── skeleton.html              DOM 骨架 + 占位符 + 顶栏导航
│   ├── index-template.html        总览页模板
│   ├── wrongbook-template.html    错题本模板
│   └── vendor/katex/              离线 KaTeX（MIT，见 NOTICE）
├── scripts/
│   ├── build.py                   构建（三层内联注入）
│   ├── smoke.py                   离线自检
│   ├── coverage.py                考点覆盖核查（只读简报）
│   ├── wrongbook.py / exam_paper.py / symbols.py / fetch_katex.py   可复用
├── schema/
│   ├── topic.schema.md            知识点 JSON 字段手册
│   └── review-plan.schema.md      考点账本 / 复习计划结构（预留）
├── references/
│   ├── component-contract.md      ★ 改动前必读
│   ├── design-tokens.md             CSS 变量清单
│   └── viz-recipes.md              演示图配方（含旧色值，待同步）
├── examples/                       示例 JSON
├── topics/                         构建输入（示例）
├── tools/scaffold.py               骨架再生脚本（从 2.1.3 快照抽取逻辑层）
├── out/                            构建输出
├── LICENSE                         自写部分许可（MIT；第三方声明见 NOTICE）
└── NOTICE                          第三方声明（KaTeX MIT）
```

## 页面导航与主题

三个页面顶栏互跳，不必依赖浏览器后退：

| 页面 | 顶栏左侧 | 顶栏右侧 |
|---|---|---|
| 知识点页 | `← 总览`、页名 | 进度条、掌握度、`错题本`、主题按钮 |
| 总览页 | `复习总览` | `错题本 →`、主题按钮 |
| 错题本页 | `← 总览` | 打印 / 导出 / 导入、主题按钮 |

主题按钮在「自动（跟随系统）→ 深色 → 浅色」之间循环，选择写进 `localStorage['kp:theme']`，三页共享。
切换后画布曲线、网格、刻度、图例一起换色（`app.js` 监听 `kp:themechange` 重绘）。
`file://` 下浏览器禁用本地存储时，跨页记忆失效但本页切换照常，页面不报错。

## 已明确的四个方向决策

1. **视觉骨架重新设计** —— 切断 2.1.3 对 teach-gen 视觉骨架的衍生关系，也是开源合规的最干净路径。
2. **服务对象改为学生** —— 主打考前突击复习；押题卷、错题本、速查表从「可选」升为主力。
3. **直观演示图保留** —— 滑块驱动的 canvas 演示、viz 配方全部保留，配色改为 CSS 变量驱动。
4. **陪学角色移除** —— 立绘 SVG、角色台词、`character` 字段、`char` 区块全部去掉；若最终要保留，恢复路径见 `HANDOFF.md`。

## 硬约束（沿用 2.1.3）

- 单文件优先：产物 HTML 可单独拷走，仅 KaTeX 是外部依赖（CDN / 本地 / 降级源码三条退路）
- 不引入 UI 框架、外部字体、外链图片；图标用内联 SVG
- 断网可读（除公式排版）；375px 无横向溢出；打印友好
- 动效包在 `prefers-reduced-motion`，关闭动效功能不减
- 模块隔离容错：公式、画布、题目、闪卡、存储各自 try/catch，一块挂了其余照常
- `expr` 只允许内容作者写入，页面不开放用户公式执行
- 内容不许编：解析、例题数字、引用不得虚构

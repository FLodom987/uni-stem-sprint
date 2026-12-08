# 知识点 JSON 字段手册（3.0 骨架版）

一个知识点 = 一个 JSON 文件 = 一个 HTML 页面。本手册只讲**数据字段**，不规定文案长短与写法（那属于内容层，见交付说明的待决项）。

相对 2.1.3 的字段变化：
- **删除** `character` 顶层字段与 `type:"char"` 区块（陪学角色移除）。
- **删除** 正文 900–1500 字的下限要求（突击复习定位，长短由复习节奏决定）。
- **新增** 可选的 `review` 复习元数据（见下），当前只存不用，为复习节奏预留。
- 其余区块、`visual`、`quiz`、`flashcards` 字段**完全沿用 2.1.3**，可直接搬旧 JSON。

## 顶层字段

| 字段 | 必填 | 类型 | 说明 |
|---|---|---|---|
| `id` | 是 | string | 输出文件名，仅字母/数字/下划线/连字符 |
| `title` | 是 | string | 页面主标题 |
| `course` | 否 | string | 课程名，显示在页头胶囊 |
| `oneLiner` | 是 | string | 一句话讲清这个知识点在干什么 |
| `prereq` | 否 | string[] | 前置知识，显示在页头 |
| `review` | 否 | object | 复习元数据，见下（当前只存不用） |
| `sections` | 是 | array | 正文区块，见下 |
| `quiz` | 建议 | array | 自测题 |
| `flashcards` | 建议 | array | 闪卡 |

### `review`（可选，预留）

```json
"review": { "importance": 3, "lastReviewed": null, "intervalDays": null, "mastery": 0 }
```

`build.py` 不校验、页面不渲染它；仅 `scripts/coverage.py` 会读取用于覆盖汇总。复习节奏模型（倒计时 / 间隔重复 / 优先级）尚未确定，字段先留位，不锁定算法。

## sections 区块

每个区块 `{"type":"...", ...}`，按顺序渲染。可用类型：

| type | 关键字段 | 说明 |
|---|---|---|
| `text` | `md` | 正文段落，极简 Markdown（**加粗**、`code`、`$行内式$`、独立 `- 列表`） |
| `formula` | `latex`, `title?`, `note?` | 独立公式块；`latex` 内反斜杠在 JSON 里写双份 |
| `symbols` | `rows:[{sym,meaning,unit}]` | 符号拆解表；`unit` 全空时整列不显示 |
| `analogy` | `md`, `title?` | 类比区 |
| `aside` | `md`, `title?` | 思路旁白 |
| `list` | `items[]`, `title?`, `ordered?` | 要点罗列 |
| `callout` | `kind: tip\|warn\|trap`, `md`, `title?` | 提示框，`trap` 为考前一栏 |
| `code` | `code`, `title?`, `note?` | 代码块 |
| `visual` | 见下 | 滑块驱动的 canvas 演示 |

**不再支持 `char`**：旧 JSON 里的 `type:"char"` 会被 `default` 分支当普通文本渲染，不会报错，但角色立绘与台词不再出现。迁移时删掉即可。

### `type:"visual"`

| 字段 | 说明 |
|---|---|
| `title`, `tag` | 标题与右上角标签 |
| `viz` | `function-plot`(默认) / `parametric` / `vector-field` / `custom` |
| `params` | `[{key,label,min,max,step,value,unit}]`，滑块；`expr` 里用 `p.<key>` 取值 |
| `series` | `[{label,expr,color?,width?,dash?}]` |
| `xRange` / `yRange` | 默认 `[-5,5]` / `[-2,2]` |
| `tRange` | 仅 parametric |
| `fx` / `fy` / `density` / `scale` | 仅 vector-field |
| `code` | 仅 custom 的绘图 JS |
| `helpers` | 定义复合函数供 `expr` 调用的 JS 源码字符串 |
| `note` | 图下引导语，写清「拖哪个滑块、看什么」 |

**配色变化（重要）**：3.0 里 `series.color` 可以不写。不写时由 `theme.css` 的 `--viz-1..4` 按曲线顺序取色，坐标轴/网格/刻度分别读 `--viz-grid / --viz-axis / --viz-tick`。显式写死 `color` 仍是最高优先级（兼容旧 JSON）。画法配方见 `references/viz-recipes.md`。

**expr 约定**：自变量 `x`（parametric 为 `t`），滑块 `p.<key>`，内置工具 `H`（`H.fact`、`H.gamma`、`H.clamp`）；必须写 `Math.sin` 这类全名。`expr` 只允许由内容作者写入，页面不开放用户输入公式执行。

## quiz 自测题

```json
{"type":"mc","q":"题干","options":["A","B","C","D"],"answer":1,"explain":"解析"}
{"type":"fill","q":"题干","answer":["可接受1","可接受2"],"explain":"解析"}
```

`answer` 为正确项下标（从 0 起）；填空题忽略大小写、去空白后精确匹配任一可接受答案。`type` 省略默认 `mc`。

## flashcards 闪卡

```json
{"front":"正面问题","back":"背面答案，$...$ 可写公式"}
```

## 最容易踩的坑

1. **LaTeX 反斜杠写双份**：`\\frac` 才是 `\frac`，写单份 JSON 解析失败，`build.py` 会中止批次。
2. **公式里的 `<` 写成 `&lt;`**：否则浏览器把 `<p_a` 当标签，KaTeX 静默失效。
3. **`expr` 必须写 `Math.` 前缀**。
4. **公式渲染依赖 KaTeX**：`--katex auto` 默认有本地 vendor 就离线、否则 CDN，两者都无时公式降级成 LaTeX 源码，其余功能不受影响。

## 最小可用示例

见 `examples/derivative-of-sine.json`（高等数学公共课，无角色、带滑块演示/自测/闪卡，可直接 `build.py` 构建）。

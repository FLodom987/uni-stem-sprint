# 复习账本与考点清单结构（3.0 预留，尚未接入主流程）

> 状态说明：这是给后续复习节奏层用的**数据结构约定**，不是已实现功能。
> 模型（倒计时 / 间隔重复 / 优先级）为交付说明里的待决项，确定后才写算法。
> 当前只有 `scripts/coverage.py` 读取本结构做「一句覆盖汇报」。

## 一、考点清单 `keypoints.json`（内部账本，不交付）

按用户此前约定：概念清单文件**不输出、不单独展示**，但功能保留——脚本照常生成/读写/回写状态，只在终端打一句简短汇总。

```json
{
  "course": "高等数学",
  "version": 1,
  "keypoints": [
    {
      "id": "kp-derivative-sine",
      "term": "正弦函数的导数",
      "aliases": ["sin 求导", "(sin x)'", "正弦求导"],
      "brief": "正弦求导得余弦，复合时乘内层导数",
      "coveredBy": ["derivative-of-sine"],
      "status": "covered"
    },
    {
      "id": "kp-chain-rule",
      "term": "链式法则",
      "aliases": ["复合函数求导", "chain rule"],
      "brief": "外层导数乘以内层导数",
      "coveredBy": [],
      "status": "uncovered"
    }
  ]
}
```

| 字段 | 说明 |
|---|---|
| `id` | 考点唯一 id |
| `term` | 标准名称 |
| `aliases` | 别名表，用于归一化匹配（同一概念多种写法） |
| `brief` | 一句话讲解，供概念卡牌使用 |
| `coveredBy` | 覆盖该考点的 topic id 列表；核查后回写 |
| `status` | `covered` / `uncovered` / `partial` |

**归一化匹配**复用 `scripts/wrongbook.py` 的 `norm()`（去 `$`/`\`/`{}`/`_`/`^`、下标数字转普通、转小写），需再叠一层 `aliases` 展开。

## 二、别名 + 只标首次出现（下划线注入约定）

概念卡牌的触发点挂在唯一文本渲染入口 `assets/app.js` 的 `inline()` / `md()`：
- 注入必须在 `esc()` **之后**；
- 跳过 `<code>` 与 `$...$` 公式内部，否则破坏 KaTeX；
- 每页**只给首次出现**的术语加下划线，避免视觉噪音与覆盖率误报；
- 概念还没有自己的页面时，卡牌「进入详细页」降级为卡内展开，补页前不出死链。

这一步由脚本注入，**模型不逐处标术语**，token 成本近似为零。

## 三、复习计划 `review-plan.json`（预留）

```json
{
  "examDate": "2026-12-20",
  "model": "countdown",
  "dailyMinutes": 45,
  "order": ["kp-chain-rule", "kp-derivative-sine"],
  "progress": { "kp-derivative-sine": { "lastReviewed": null, "mastery": 0 } }
}
```

`model` 取值待定；未定之前 `coverage.py` 不写这个文件，也不生成任何报告文件。

## 四、覆盖核查的输出约定（用户已确认）

- 只做**简单汇报**：终端一句汇总，形如「共 12 个考点，已覆盖 9，未覆盖 3：链式法则、…」；
- **不产出报告文件**、不弹出概念总览页；
- 账本 `status` 由脚本静默回写，不展示给用户。

# 交付说明 / HANDOFF

3.0 重定位交付：备份已完成、骨架搭好、前端视觉已落地（知识点页 + 总览页 + 错题本统一为「纸墨」主题），构建与自检通过，可直接打包分发。

## 一、这次做了什么

| 动作 | 结果 |
|---|---|
| 备份 2.1.3 真身 | `backup/uni-stem-study-page-2.1.3-20261207/`（48 文件）+ 同名 `.zip`；逐文件 SHA-256 与真身一致，ZIP `testzip()` 通过；`backup/BACKUP-INFO.txt` 记位置与回滚方式 |
| 视图/逻辑分离 | `theme.css`（前端地盘）/ `app.js`（冻结）/ `skeleton.html`（DOM 骨架）；`build.py` 构建时内联注入，产物仍是单文件 HTML |
| 角色层移除 | 逻辑层的 `ameSvg/ameSay/portrait` 整段、`char` 分支、页头立绘容器、答题反馈演出全部切干净；`app.js` 通过 `node --check` |
| 配色联动 | 曲线/坐标轴颜色改读 `--viz-*` CSS 变量（旧 JSON 里写死 `color` 仍优先，向后兼容） |
| 构建/自检改造 | `build.py` 接入三层注入、去掉角色与慢学字数校验；`smoke.py` 去掉硬编码本机 node 路径、认识新占位符 |
| 数据层 | `topic.schema.md`（3.0 版）、`review-plan.schema.md`（预留）、`coverage.py`（只读简报）、学生向公共课示例 |
| 交接文档 | README / 本文件 / `component-contract.md` / `design-tokens.md` |
| 页面导航 | 三页顶栏互跳：知识点页加 `← 总览` 与 `错题本` 按钮，总览页加 `错题本 →` 与 KPI 错题数字链接，错题本页原有 `← 总览` 保留 |
| 主题切换 | `assets/theme-boot.js` 三页共用：自动 / 深色 / 浅色 三档循环、`localStorage` 跨页记忆、`<head>` 内先落属性防首屏闪白；`app.js` 收到 `kp:themechange` 重读 `--viz-*` 重绘画布与图例；`smoke.py` 增加导航与主题两项校验 |

**技能真身零改动**：`~/.agents/skills/uni-stem-study-page/` 一个文件都没动，两个 junction 未受影响。本包是独立目录，不是安装到技能目录里的产物。

## 二、实测状态（如实标注）

- `build.py`：`python scripts/build.py --topics topics/ --out out/ --title "复习总览"` **实测通过**（KaTeX local 模式）；产出 `derivative-of-sine.html` 59.5 KB、`index.html` 13.8 KB、`manifest.json`，并随页携带本地 KaTeX
- `wrongbook.py`：`python scripts/wrongbook.py --topics topics/ --out out/ --title "错题本"` **实测通过**；产出 `wrongbook.html` 34.9 KB（1 页 / 3 题）
- `smoke.py`：`python scripts/smoke.py --out out/` **实测通过**，3 个页面「全部检查通过」——占位符零残留、内联 JS 语法 OK、3 条可视化表达式 `BAD=0`、题目答案下标 OK、KaTeX 检测与模块隔离 OK；已扩展识别错题本的 `wb-data` 数据块，并逐页校验「主题切换」与「导航入口」
- 三层注入核查：产物内 `--viz-1` / `VIZC` / `pickColor` / `kp:theme` / `data-theme-toggle` 均在；`hd-pe` / `ameSvg` / `ameSay` / `CHAR_ON` / `CNAME` / `case 'char'` / `portrait(` 等 8 处角色残留全部为 0
- `coverage.py`：无账本只读简报、带账本覆盖判定（示例输出「覆盖核查：共 4 个考点，充分 0、单页 3、未覆盖 1」）均 **实测通过**；默认不写盘已校验（跑前后账本 SHA-256 一致）
- `app.js` / `theme-boot.js`：`node --check` 均 **通过**
- 前端视觉：`theme.css` 已重做为「馆藏复印本 / 纸墨」主题（浅色 + 深色 + 系统偏好三档、700/390 响应式、打印样式）；总览页与错题本模板也已统一到同一套 token，构建产物与 assets 逐字节一致
- 浏览器实测（Edge 无头，1280 宽）：知识点页浅色、**点击主题按钮后的深色**（背景、卡片、曲线、按钮文案同步切换）、总览页、错题本页均正常；深色截图证明「点击 → 设属性 → CSS 生效 → 画布重绘」整条链路可用
- 窄屏实测（iframe 精确 390px）：`scrollWidth = clientWidth = 390`，**无横向溢出**，顶栏三个控件（总览 / 错题本 / 主题）全部可见可点

## 三、未覆盖范围（明确不在这包里）

1. **视觉设计**：已完成——`theme.css` 为原创纸墨主题，总览页与错题本模板同套 token；后续若需微调仍只改 `theme.css`。
2. **内容层**：突击复习的写法规范（替代 `writing-style.md` 的七段慢学骨架）、复习节奏模型、正式触发词与 `SKILL.md` 重写 —— 都依赖第五节的待决项，尚未动工。
3. **概念卡牌 / 下划线注入**：`schema/review-plan.schema.md` 只给了结构与注入约定，`app.js` 里**尚未实现**下划线与卡牌。这是 2.2.0 数据层的活儿。
4. **总览页 / 错题本模板的视觉**：已统一为纸墨风（`index-template.html`、`wrongbook-template.html` 内联 token 与 `theme.css` 一致），页面逻辑未改；旧青蓝配色已清除。
5. **押题卷题库外置**：`exam_paper.py` 里题库仍写死磁性物理样例，换公共课示例时一并外置。
6. **示例配色同步**：`references/viz-recipes.md` 的配方仍带旧色值（`#4F46E5` 等），换主题后需统一到 `--viz-*` 或新 token。
7. **发布动作**：不代建仓库、不代 push、不代上架。
8. **画布 y 轴负刻度的负号被裁**（已知未修）：`app.js` 把刻度文字右对齐到 `PAD*0.4-4`（约 12px），`-1.2` 这类带负号的标签左端会落到画布外，显示成 `1.2`。修法是把右对齐位置改到 `PAD*0.75`（约 30px），属逻辑层一行改动；不在导航 / 主题范围内，未擅自改。

## 四、合规现状（开源前必清）

- 2.1.3 的 `SKILL.md` 自述 `base: SkillHub teach-gen v1.0.0 (@erich1566)，保留其视觉骨架`，官方技能页无 License、写「内容版权归原作者所有」。**视觉骨架彻底重做**是切断衍生关系的关键，本包的 `theme.css` 与两个模板均为原创「纸墨」主题（文件头已声明未复用既有模板/配色/角色素材），不含原配色 token、角色 SVG、动效设定。
- 本包已剔除：`_meta.json`（第三方 ownerId / slug）、`index.js`（废弃 CLI）、4 个 `template.html.bak-*`、4 个 `.bak`、`__pycache__`、`USAGE.md`（私有路径/双端配置）、`writing-style.md` 与 `visual-style.md` 的慢学/角色内容。
- KaTeX 是 MIT 公共依赖，官方 LICENSE 原文已放入 `NOTICE`（取自 v0.16.9 官方仓库，未改写）。
- 自写部分采用 **MIT 许可证**，完整文本见 `LICENSE`；版权持有人 Flodom（2026）。仓库名定为 `uni-stem-sprint`。
- 以上是风险规避清单，**不是法律意见**；若要绝对稳妥，取得原作者书面授权或做一次版权检索。

## 五、五个待决项（换前端之前或并行拍板）

1. **陪学角色最终删还是留** —— 本包按删做。若要恢复：从 `backup/` 的 `template.html` 取回第 2 节角色层、`case 'char'`、页头 `hd-pe` 容器与 `boot('页头')` 里的立绘分支、`finish()` 里的 `ameSay` 一行，再加回 `character` 字段即可；不影响主干。
2. **复习节奏模型** —— 考前倒计时 / 间隔重复 / 考点优先级，三选一或组合。决定 `review-plan.json` 与 `SKILL.md` 工作流。
3. **2.2.0 是否单独落地** —— 概念账本 + 下划线卡牌的数据层，是先做成 2.2.0，还是直接并入 3.0。本包只预留了结构，未实现。
4. **视觉设计由谁出** —— 前端接手 / 你自己 / 先出一版 token 草案。
5. **仓库名** —— 定为 `uni-stem-sprint`；许可证已定为 MIT（见第四节）。

## 六、版本与回滚

- 当前基线：`2.1.3`；本包目标：`3.0.0`（MAJOR，重新定位）。本包**不改**任何版本号，因为 SKILL.md 尚未重写。
- 回滚：删掉本目录即可，真身从未改动。若误动了真身，用 `backup/uni-stem-study-page-2.1.3-20261207/` 覆盖回去（junction 两端会同步）。
- 骨架再生：`python tools/scaffold.py` 会从 `backup/` 里的 2.1.3 快照重新生成 `app.js` / `skeleton.html` / `theme.css`。**注意它会覆盖前端已改的 `theme.css`**，前端开工后不要重跑，或先备份自己的 `theme.css`。

## 七、下一阶段顺序（供参考）

1. 前端接手 `theme.css`，完成视觉重做与契约自查（本阶段终点）
2. 拍板五个待决项
3. 内容层：突击复习写法规范、触发词、示例换成公共课、题库外置
4. 视决定做 2.2.0 或并入 3.0：概念卡牌 + 下划线注入 + 覆盖核查
5. 重写 `SKILL.md`（3.0.0）、README 面向学生
6. 五阶段自检 → 单独的安装确认 → 用户自行发布

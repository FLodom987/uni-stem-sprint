# 理工科可视化画法配方

给 `visual` 区块用的现成套路。所有 `expr` 都遵循同一约定：

- 自变量一律是 `x`（或 parametric 里的 `t`）
- 滑块值一律通过 `p.<key>` 取
- 必须写 `Math.` 前缀
- 工具函数通过 `H.` 调用（`H.fact`、`H.gamma`）
- 函数曲线超出 `yRange` 的部分会被自动裁剪，不会被忽略

## 一、函数曲线（function-plot）

### 1. 泰勒多项式逼近

```json
"helpers":"function fact(k){var r=1;for(var i=2;i<=k;i++)r*=i;return r;}\nfunction taylorSin(x,n){var s=0;for(var k=0;k<=n;k++)s+=Math.pow(-1,k)*Math.pow(x,2*k+1)/fact(2*k+1);return s;}",
"series":[
  {"label":"sin x","expr":"Math.sin(x)","color":"#4F46E5","width":2},
  {"label":"n 阶多项式","expr":"taylorSin(x,p.n)","color":"#DC2626","width":2}
]
```

配 `params:[{"key":"n","label":"展开阶数","min":0,"max":8,"step":1,"value":2}]`，
`xRange` 取 `[-6.283,6.283]`。拖滑块时逼近区间的扩张肉眼可见。

### 2. 二阶系统自由振动（阻尼）

```json
"helpers":"function resp(t,p){var z=p.zeta,wn=p.wn;if(Math.abs(z-1)<1e-9)return (1+wn*t)*Math.exp(-wn*t);if(z<1){var w=wn*Math.sqrt(1-z*z);return Math.exp(-z*wn*t)*(Math.cos(w*t)+z/Math.sqrt(1-z*z)*Math.sin(w*t));}var s=Math.sqrt(z*z-1);return Math.exp(-z*wn*t)*(Math.cosh(wn*s*t)+z/s*Math.sinh(wn*s*t));}",
"series":[
  {"label":"响应 x(t)","expr":"resp(x,p)","color":"#4F46E5"},
  {"label":"衰减包络","expr":"Math.exp(-p.zeta*p.wn*x)","color":"#9CA3AF","dash":[5,4]},
  {"label":"","expr":"-Math.exp(-p.zeta*p.wn*x)","color":"#9CA3AF","dash":[5,4]}
]
```

配 `zeta`（0→2，step 0.05）和 `wn`（0.5→3）两个滑块，`xRange` 取 `[0,12]`。
注意 `z>=1` 分支必须单独处理，否则 `Math.sqrt(负数)` 会得到 NaN，整条曲线消失。

### 3. 傅里叶级数部分和逼近方波

```json
"helpers":"function sq(x,n){var s=0;for(var k=1;k<=n;k+=2)s+=Math.sin(k*x)/k;return 4/Math.PI*s;}",
"series":[{"label":"部分和","expr":"sq(x,p.n)","color":"#DC2626"}]
```

`n` 建议奇数步进 `{"key":"n","min":1,"max":99,"step":2}`，`yRange` 留宽一点（吉布斯现象会冲出 ±1）。

### 4. 包络 / 渐近线 / 参考线

用 `dash` 画虚线参考，是很省力的讲解手段：

```json
{"label":"y = 1","expr":"1","color":"#9CA3AF","width":1,"dash":[4,4]}
```

## 二、参数曲线（parametric）

函数用 `xt`、`yt`，变量是 `t`。适合没法写成 `y=f(x)` 的图形。

### 李萨如图形

```json
"viz":"parametric","tRange":[0,6.283185307],
"params":[
  {"key":"a","label":"x 频率","min":1,"max":6,"step":1,"value":3},
  {"key":"b","label":"y 频率","min":1,"max":6,"step":1,"value":2},
  {"key":"ph","label":"相位差","min":0,"max":6.283,"step":0.05,"value":1.57}
],
"series":[{"label":"轨迹","xt":"Math.sin(p.a*t+p.ph)","yt":"Math.sin(p.b*t)","color":"#0891B2"}],
"xRange":[-1.2,1.2],"yRange":[-1.2,1.2]
```

## 三、矢量场（vector-field）

`fx`、`fy` 是 x、y 的函数（注意不是 t）。适合梯度场、电场、相平面。

```json
"viz":"vector-field","fx":"-p.k*y","fy":"x","density":18,
"params":[{"key":"k","label":"阻尼系数","min":0,"max":2,"step":0.05,"value":0.3}]
```

不写 `scale` 时箭头长度自动按网格归一化，一般不写就够了。

## 四、逃生口：custom

当上面三类都表达不了时（受力分析图、几何标注、 apparatus 示意图），用 `custom`。

它会拿到这几个参数，用原生 canvas API 自由作画：

```js
new Function('ctx','p','W','H','helper', code)(ctx, P, W, H, HELPERS)
```

可用变量：`ctx`（2D 上下文，已按设备像素比缩放）、`p`（滑块值）、
`W`/`H`（CSS 像素宽高）、`helper`（同 `H`）。**画布不会自动清空**，需要自己 `clearRect`。

示例 —— 画一条随滑块变粗的线段：

```json
"viz":"custom",
"params":[{"key":"w","label":"线宽","min":1,"max":20,"step":1,"value":6}],
"code":"ctx.clearRect(0,0,W,H);ctx.strokeStyle='#4F46E5';ctx.lineWidth=p.w;ctx.beginPath();ctx.moveTo(40,H/2);ctx.lineTo(W-40,H/2);ctx.stroke();"
```

## 五、通用经验

1. **采样点数**：function-plot 按画布宽度 ×2 采样，极陡或高频曲线建议把 `xRange` 拉近，而不是加采样点。
2. **NaN 会断线**：`Math.sqrt(-1)`、`Math.log(0)` 会让该点被跳过形成断点。复杂公式建议在 `helpers` 里加保护。
3. **值域截断**：曲线被夹在 `yRange` 边界上，这是刻意的，避免某点发散把整张图压扁。真需要完整形状就放宽 `yRange`。
4. **滑块步进**：`step` 决定显示几位小数，0.05 会显示两位小数，别设成 0.0000001。
5. **每个可视化都要写 `note`**，明确告诉读者「拖哪个滑块、看什么变化」。没有引导的滑块，学习效果是零。
6. **移动的「点」不要写成函数曲线**。`series` 的 `expr` 是 y=f(x)，横轴永远是 x；想画「某个状态点随滑块沿曲线移动」，写 `{"expr":"0.6-p.x"}` 只会得到一条横贯全图的水平线——那是把**状态量当成了自变量**。这类需求走 `custom`，用 `ctx.arc(SX(28+p.x), SY(0.6-p.x), 7, 0, 6.28)` 画点，再补两条到坐标轴的投影虚线。
7. **等比例坐标才能谈角度**。图上写「45°」，就得让 x、y 每个单位占相同像素：`var s=Math.min(aw/xspan, ah/yspan)`，再按 s 换算并居中。否则「斜率 1」画出来可能是 30° 或 60°。
8. **图注里的 `$...$` 需要显式渲染**。`viz-note` 走的是 `md()`，不会自动过 KaTeX；模板已在 `drawVisual` 里补了 `math(noteEl)`。自行改模板时别漏掉，否则页面会直接露出 `$Z=28+x$` 的字面量。
9. **canvas 的 y 轴朝下，画物理能级图必翻车**。能量高 ⇔ y 小。写能级图前先钉死一句「高能级用更小的 y」，否则 t₂g/e_g、成键/反键、n/π* 这类上下关系极易画反。八面体场里 `t2g` 在下（−4Dq）、`e_g` 在上（+6Dq），且 `3×(−4Dq)+2×(+6Dq)=0`（重心守恒）——把这条守恒式写进图里，画反了当场看得出来。
10. **画布固定是 `H = 0.52×W`**（宽度随卡片，桌面端约 450–520 px 高）。custom 代码要按这个比例去铺内容，否则会像左边塞满、下面空一大片。两个坐标轴量级差得远时（比如 x 是 1–20 的轴比、y 是 0–0.55 的退磁因子），**必须分别算 sx、sy**；照搬「等比例 `s=Math.min(...)`」的写法会把 y 方向压成十几像素高的一条线。
11. **箭头长度别跟着真实场强走**。$1/R^3$ 这类量在滑块范围内能差 30 倍，按真实值画箭头不是巨大就是消失；改成只按 $1/R$（或固定 2:1 比例）画，并在 `note` 里写一句「箭头长度做了夸张，真实值看读数」。图注里说清这一点，比画得"精确"但看不见更有用。
12. **多子图比对别硬塞一张图**。「五类磁性各自的 1/χ–T 曲线」这种需求，画成 5 条线叠在一张坐标里必然糊成一团；改成 2×3 网格的**小面板**，每格一套局部坐标系 + 一句副标题，可读性高一个数量级。骨架：

```js
var cols=3, rows=2, gx=14, gy=22, mx=16, my=8;
var pw=(W-2*mx-(cols-1)*gx)/cols, ph=(H-2*my-(rows-1)*gy)/rows;
function panel(i,title,sub,noAxes){
  var c=i%cols, r=Math.floor(i/cols);
  var x0=mx+c*(pw+gx), y0=my+r*(ph+gy);
  var ax0=x0+36, ax1=x0+pw-12, ay0=y0+50, ay1=y0+ph-22;
  function X(t){return ax0+(t-TX0)/(TX1-TX0)*(ax1-ax0);}
  function Y(v){return ay1-(v-VY0)/(VY1-VY0)*(ay1-ay0);}
  ... // 画边框 / 标题 / 轴，返回 {X,Y,x0,y0}
}
```

   要点：① 所有面板共用同一套 `TX0..VY1` 值域，才谈得上横向比较；② 这个值域要**包含负半轴**，否则「反铁磁外推截距 $T_P<0$」根本没地方画；③ 最后一格可以不放曲线，改放「怎么读这张图」的文字说明，比空着好。

13. **画布内文字离边界至少留 14 px**。`Y(v)` 在值域端点处就贴着面板下沿，标注再 `+14` 直接被裁掉一半——图上看是「文字压在边框上」。写标注前先算一句「这个 y 距 ay1 还有多少像素」，不够就把值域往负方向放宽（例如 `VY0=-0.55` 给零线下方腾地方），而不是把字往上顶（会压到坐标轴和 `O` 刻度）。

14. **画磁滞回线要有两支，且横轴得开到 $\sim4H_c$**。单支 tanh 只画出 S 形磁化曲线，没有回线。两支的写法：

```js
function up(h){return Bs*Math.tanh((h+Hc)/a);}   // 上行支：H=0 处为 +Br，B=0 于 -Hc
function lo(h){return Bs*Math.tanh((h-Hc)/a);}   // 下行支：H=0 处为 -Br，B=0 于 +Hc
```

   于是 $B_r=B_s\tanh(H_c/a)$、「$H_c$ 在负半轴」都自动成立，不用手算。横轴若只开到 $1.5H_c$，两支几乎重合，看起来像一条线（本项目的第一次就是这个问题）；开到 $\pm4H_c$ 以上回线才张得开。填充面积用 `up` 正向走一遍、`lo` 反向走一遍再 `closePath()`，面积数值就是 $W_h=\oint B\,\mathrm dh$。

15. **读数卡要挑曲线不经过的角落**。回线在正场区饱和于 $+B_s$、负场区饱和于 $-B_s$，所以「左上角」通常是空的（那里是负饱和区上方），把半透明白底卡片放那儿最安全；直接往右上角写会压在饱和平台上。给卡片铺 `rgba(255,253,249,0.95)` 底 + 1 px 边框，比描边文字干净。

## 六、custom 骨架：坐标轴 + 曲线 + 移动点

比从零硬画更稳的做法，是先把「读数坐标系」搭好，再往上叠元素：

```js
var xL=0,xR=10,yB=0,yT=5;                    // 数据范围
var pL=56,pR=24,pT=24,pB=64;                 // 四边留白（给刻度和轴标题）
var aw=W-pL-pR, ah=H-pT-pB;
var s=Math.min(aw/(xR-xL), ah/(yT-yB));      // 等比例缩放 → 45° 才是真 45°
var gw=s*(xR-xL), gh=s*(yT-yB);
var ox=pL+(aw-gw)/2, oy=pT+(ah-gh)/2;        // 居中
function SX(v){return ox+(v-xL)*s;}
function SY(v){return oy+gh-(v-yB)*s;}
ctx.clearRect(0,0,W,H);
// 叠放顺序：网格 → 轴 → 曲线 → 数据点 → 滑块标记 → 文字标注
```

几条踩过的坑：

- **机制说明放在曲线上方的空白带**，别塞进曲线与坐标轴之间——那里会被斜线和投影虚线穿过。
- **标签会互相压**：若某数据点同时是滑块起点（比如 Ni-Cu 的 x=0 就落在 Ni 上），删掉它的静态数值，交给滑块标签显示。
- **窄屏做减法**：`W<640` 时把角标、面板整段跳过，硬塞只会重叠。
- **中文字体**：`ctx.font='11px "PingFang SC","Microsoft YaHei",sans-serif'`，只写 `sans-serif` 在 Windows 上会掉到很难看的回退字体。

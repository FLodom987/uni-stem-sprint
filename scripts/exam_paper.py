# -*- coding: utf-8 -*-
"""整卷押题生成器：把题库渲染成可作答、可展开解析、可打印的试卷页。

与知识点页面（build.py）的区别：这里是「一张卷子」，不是「一个知识点」。
五大型固定为 选择 / 填空 / 名词解释 / 计算 / 简答，页面自带：
计时（120 min，localStorage 续跑）、选择点选判分、填空行内输入、
逐题解析折叠、全部展开、打印样式、URL 加 #showall 直接出答案版。

用法：
    1. 改下面的 P1..P6 路径与 CHOICES / BLANKS / CONCEPTS / CALCS / ESSAYS 五组数据；
    2. python exam_paper.py --out ../study-pages/exam.html
    3. 页内 <link> 指向同目录 vendor/katex/（从 study-pages/vendor 复用，或 copy 一份）。

题库字段（examples/ 里的磁性物理卷即按此结构）：
    选择   {q, opts[4], ans(正确项下标), why, tag:(标签, 页面名)}
    填空   {q(用 [[1]] 占位), ans, why, tag}
    名词   {q, sol, tag}          计算/简答同名词解释，sol 写分步与评分点
"""
import io
import os
import argparse
import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "study-pages", "exam.html")

P1 = "magnetism-classification.html"
P2 = "orbital-spin-moment.html"
P3 = "atomic-moment-hund.html"
P4 = "rare-earth-vs-transition.html"
P5 = "orbital-quenching.html"
P6 = "alloy-magnetism.html"

# ============================================================ 题库

CHOICES = [
    dict(
        q=r"磁极化强度 $J$ 与磁化强度 $M$ 在 SI 中的关系是：",
        opts=[r"$J=M$", r"$J=\mu_0 M$", r"$J=M/\mu_0$", r"$J=\chi M$"],
        ans=1,
        why=r"<p>SI 中 $J=\mu_0M$，单位 T；于是 $B=\mu_0H+J$。$M=\chi H$ 是磁化强度的定义式，与 $J$ 无关。选 A 是把两个量当成同一个物理量（在 CGS 里数值确实相同，但单位制不同），选 C 是把换算方向做反了。</p>",
        tag=("第一章 · J 与 M", P1),
    ),
    dict(
        q=r"磁化率 $\chi$ 与相对磁导率 $\mu_r$ 的关系是：",
        opts=[r"$\mu_r=\chi$", r"$\mu_r=1+\chi$", r"$\mu_r=\mu_0(1+\chi)$", r"$\mu_r=1-\chi$"],
        ans=1,
        why=r"<p>由 $B=\mu_0(H+M)=\mu_0(1+\chi)H=\mu_0\mu_rH$ 得 $\mu_r=1+\chi$，无量纲。抗磁体 $\chi<0$ 但绝对值极小，$\mu_r$ 略小于 1（如铜 0.99999）。选 C 是把 $\mu_0$ 的位置放错——$\mu=\mu_0\mu_r$ 才是带单位的绝对磁导率。</p>",
        tag=("第一章 · 磁化率", P1),
    ),
    dict(
        q=r"某材料高温段 $1/\chi$ 与 $T$ 成直线，外推到 $1/\chi=0$ 得截距 $T_P=-45$ K。该材料最可能是：",
        opts=["顺磁体", "铁磁体", "反铁磁体", "抗磁体"],
        ans=2,
        why=r"<p>$1/\chi$–$T$ 直线的截距就是顺磁居里温度 $T_P$。$T_P<0$ 是反铁磁的标志（$T_N$ 以上呈居里-外斯行为，但外推截距落在负温区）；顺磁 $T_P\approx0$、铁磁 $T_P=T_C>0$；抗磁的 $\chi$ 是负值且几乎不随温度变化，$1/\chi$ 是一条水平负值，不会与 $T$ 轴相交。</p>",
        tag=("第一章 · 1/χ–T 指纹", P1),
    ),
    dict(
        q=r"关于抗磁性，下列说法正确的是：",
        opts=[
            r"$\chi$ 为小正值，随 $T$ 按 $1/T$ 减小",
            r"$\chi$ 为小负值（约 $10^{-5}$），与温度几乎无关",
            r"$\chi$ 为负且绝对值很大，可达 $-10^{3}$",
            r"只有含未成对电子的原子才具有抗磁性",
        ],
        ans=1,
        why=r"<p>抗磁来自外场对电子轨道运动的感生（楞次定律式）效应，本质上所有物质都有，量级 $10^{-5}$、符号为负、基本不随温度变。它常被更强的顺磁或铁磁背景掩盖，只在闭壳层物质中单独显现。含未成对电子的是顺磁/铁磁的来源，不是抗磁的前提。</p>",
        tag=("第一章 · 五类磁性", P1),
    ),
    dict(
        q=r"磁偶极子的远场中，与偶极中心等距的轴线上一点与赤道线上一点，磁场强度之比 $H_{\text{轴}}:H_{\text{赤}}$ 为：",
        opts=[r"$1:2$", r"$2:1$", r"$4:1$", r"$1:1$"],
        ans=1,
        why=r"<p>$H_{\text{轴}}=2m/(4\pi R^{3})$，$H_{\text{赤}}=m/(4\pi R^{3})$，比值恒为 2。这个 2 倍与距离无关，是偶极场方向因子 $(3\cos^2\theta-1)$ 在 $\theta=0$ 与 $\theta=\pi/2$ 的取值差。记反是 1.1 题最常见的失分点。</p>",
        tag=("第一章 · 偶极远场", P1),
    ),
    dict(
        q=r"一根极细长的磁针沿长轴方向磁化，其退磁因子 $N$ 约为：",
        opts=[r"$0$", r"$1/3$", r"$1/2$", r"$1$"],
        ans=0,
        why=r"<p>沿长轴磁化时磁极相距最远、张开角最小，体内几乎不产生反向场，$N_\parallel\to0$；与之配对的是 $N_\perp\to1/2$。球体三个方向都是 $1/3$；垂直板面磁化的大薄片 $N=1$。记住 $N_x+N_y+N_z=1$ 这条守恒式，长棒的 $(0,\tfrac12,\tfrac12)$ 就不用背。</p>",
        tag=("第一章 · 退磁因子", P1),
    ),
    dict(
        q=r"一块大薄片沿垂直板面方向均匀磁化至 $M$，忽略边缘效应，板内磁感应强度 $B$ 为：",
        opts=[r"$\mu_0 M$", r"$0$", r"$2\mu_0 M$", r"$\mu_0 M/2$"],
        ans=1,
        why=r"<p>薄片垂直磁化时 $N=1$，$H_d=-M$，故 $B=\mu_0(H+M)=\mu_0(-M+M)=0$。磁力线全部从正面磁极穿出、绕到背面，板内没有净磁通。这正是「薄片不能直接用来测 $B$–$H$ 曲线」的原因——必须闭环或做退磁修正。</p>",
        tag=("第一章 · 退磁场", P1),
    ),
    dict(
        q=r"闭合软铁环上开一条很窄的气隙后，环内退磁场 $H_d$ 与闭合时相比：",
        opts=[
            r"仍为零，因为环仍近似闭合",
            r"由零变为约 $-M\,l_g/(l_g+l_i)$，并随气隙加宽而增大",
            r"恒等于 $-M$，与气隙宽度无关",
            r"变为正值，方向与 $M$ 相同",
        ],
        ans=1,
        why=r"<p>开缺口后 $N=l_g/(l_g+l_i)$，$H_d=-NM$。气隙极窄时 $N\ll1$，$H_d$ 很小但仍不为零；气隙加宽到与铁芯同长时 $N\to1/2$。$H_d$ 永远与 $M$ 反向（「退」字的来历），不可能取正值。</p>",
        tag=("第一章 · 缺口环", P1),
    ),
    dict(
        q=r"$B$–$H$ 磁滞回线所围面积 $\oint B\,\mathrm{d}H$ 的物理意义是：",
        opts=[
            "材料的饱和磁化强度",
            "每个磁化循环、单位体积的磁滞损耗",
            "材料的最大磁导率",
            "退磁场在体内做的功",
        ],
        ans=1,
        why=r"<p>$W_h=\oint B\,\mathrm{d}H$，单位 J/m³，是单位体积材料每完成一个磁化循环所耗散的能量，微观上来自畴壁的不可逆位移（巴克豪森跳跃）与畴转动滞后。软磁要求它越小越好，硬磁反而希望回线「胖」——那里的面积对应可用的磁能积。</p>",
        tag=("第一章 · 磁滞损耗", P1),
    ),
    dict(
        q=r"做 50 Hz 变压器铁芯，最合适的材料应具有：",
        opts=[
            r"高 $H_c$、高 $B_r$",
            r"低 $H_c$、高 $\mu$、高 $B_s$、低损耗",
            r"高 $H_c$、低 $B_s$",
            r"矩形比 $B_r/B_s$ 接近 1",
        ],
        ans=1,
        why=r"<p>变压器铁芯每个周期要被反复磁化，损耗正比于回线面积，所以要软磁：矫顽力小、磁导率高、饱和磁感高、电阻率大（抑制涡流）。D 描述的是矩磁材料，用于记忆元件、磁放大器、脉冲变压器，与功率变压器不是一回事。</p>",
        tag=("第一章 · 软磁与硬磁", P1),
    ),
    dict(
        q=r"起始磁导率 $\mu_i$ 的定义是：",
        opts=[
            r"初始磁化曲线在原点处的切线斜率 $(\mathrm{d}B/\mathrm{d}H)_{H\to0}$",
            r"初始磁化曲线上的最大斜率",
            r"$B_s/H_s$",
            r"回线在 $H=0$ 处的斜率",
        ],
        ans=0,
        why=r"<p>$\mu_i$ 是退磁态样品从 $H=0$ 起步时的极限斜率，反映畴壁在零场附近的可逆位移难易，对应最弱的钉扎。B 是最大磁导率 $\mu_{\max}$；D 更接近回复磁导率。工程上 $\mu_i$ 对材料缺陷、应力、频率极其敏感，是软磁牌号的核心指标之一。</p>",
        tag=("第一章 · 六种磁导率", P1),
    ),
    dict(
        q=r"一个未成对电子的自旋磁矩大小为（取 $g=2$）：",
        opts=[r"$1\,\mu_B$", r"$\sqrt{3}\,\mu_B$", r"$2\,\mu_B$", r"$\sqrt{2}\,\mu_B$"],
        ans=1,
        why=r"<p>$\mu_s=g\sqrt{s(s+1)}\,\mu_B$，$s=1/2$ 时 $2\sqrt{3/4}=\sqrt3\approx1.73$。$1\,\mu_B$ 是它在外场方向的最大投影（$g s=1$），不是模长——这个区别在算总磁矩时经常被混掉。</p>",
        tag=("第二章 · 自旋磁矩", P2),
    ),
    dict(
        q=r"Fe$^{3+}$（3d$^5$）的基态磁矩（自旋式）约为：",
        opts=[r"$3.87\,\mu_B$", r"$4.90\,\mu_B$", r"$5.92\,\mu_B$", r"$6.93\,\mu_B$"],
        ans=2,
        why=r"<p>3d$^5$ 半满，5 个未成对电子同向排列：$S=5/2$，$L=0$，$\mu=2\sqrt{S(S+1)}=\sqrt{5\times7}=5.92\,\mu_B$，与实验 5.9 吻合极好。其余三个数分别对应 $n=3,4,6$ 的 $\sqrt{n(n+2)}$，是典型的「数错未成对电子」的干扰项。</p>",
        tag=("第二章 · 洪德规则", P3),
    ),
    dict(
        q=r"稀土离子（4f）的磁矩用 $g_J\sqrt{J(J+1)}\,\mu_B$ 计算与实验符合较好，而 3d 过渡族必须改用自旋式，根本原因是：",
        opts=[
            "4f 电子数更多，统计平均更准",
            "4f 半径小、被 5s5p 屏蔽，晶场作用弱，轨道角动量未被冻结",
            "4f 电子的自旋-轨道耦合可以忽略，所以 $J$ 好定义",
            "3d 电子本来就没有轨道角动量",
        ],
        ans=1,
        why=r"<p>判据是晶场劈裂与自旋-轨道耦合谁更大。4f 轨道半径仅约 0.03 nm，外面裹着 $5s^25p^6$，晶场只有 $10^2$ K 量级，小于自旋-轨道耦合（$10^3$ K），$L$、$S$ 仍耦合成好量子数 $J$。3d 直接暴露在配位场中，晶场 $10^3$–$10^4$ K，$L$ 被锁死。C 说反了：4f 的自旋-轨道耦合恰恰是强的；D 错，3d 有轨道角动量，只是被晶场冻住了。</p>",
        tag=("第二章 · 稀土 vs 过渡", P4),
    ),
    dict(
        q=r"Fe-Co 合金的平均原子磁矩在 Fe$_7$Co$_3$ 附近达到极大（约 $2.5\,\mu_B$），继续增加 Co 反而下降，原因是：",
        opts=[
            "Co 的原子磁矩比 Fe 小，稀释了磁性",
            r"$\uparrow$ 自旋副带已填满，新增电子只能进 $\downarrow$ 副带，每个电子把磁矩拉低 $1\,\mu_B$",
            "合金有序化使 Fe 的磁矩完全消失",
            "晶格常数随 Co 含量单调减小",
        ],
        ans=1,
        why=r"<p>刚带模型下，$\uparrow$ 副带填一个电子磁矩 $+1\,\mu_B$，$\downarrow$ 副带填一个电子 $-1\,\mu_B$。上升段斜率 $+1$ 一直持续到 $\uparrow$ 带填满（平均外层电子数约 26.3，即 Fe$_7$Co$_3$），此后斜率翻成 $-1$，于是出现折线峰。峰的位置由能带容量决定，不是元素磁性大小的简单叠加。</p>",
        tag=("第二章 · Slater-Pauling", P6),
    ),
]

BLANKS = [
    dict(
        q=r"SI 中真空磁导率 $\mu_0=$ [[1]] H/m。",
        ans=r"$4\pi\times10^{-7}\approx1.257\times10^{-6}$",
        why=r"<p>这是把 $B$、$H$ 单位串起来的关键常数；答题写 $4\pi\times10^{-7}$ 或 $1.26\times10^{-6}$ 都对，只写 $1.26$ 会丢量级分。</p>",
        tag=("第一章 · 基本常数", P1),
    ),
    dict(
        q=r"磁偶极矩与磁矩的关系为 $j_m=$ [[1]]，其单位为 Wb·m。",
        ans=r"$\mu_0 m_m$",
        why=r"<p>两者描述同一个磁体，只差一个 $\mu_0$；$m_m$ 的单位是 A·m²，乘以 $\mu_0$ 后变成 Wb·m。1.1 题里若先求出 $m_m$ 而题目要 $j_m$，别忘乘 $\mu_0$。</p>",
        tag=("第一章 · 磁偶极矩", P1),
    ),
    dict(
        q=r"磁偶极子轴线上距中心 $R$ 处的磁场强度 $H=$ [[1]]（用 $m_m$、$R$ 表示）。",
        ans=r"$2m_m/(4\pi R^{3})$",
        why=r"<p>赤道方向是它的一半 $m_m/(4\pi R^{3})$。两处都按 $1/R^3$ 衰减，与点电荷的 $1/R^2$ 不同。</p>",
        tag=("第一章 · 偶极远场", P1),
    ),
    dict(
        q=r"均匀磁化的球体，其退磁因子 $N=$ [[1]]。",
        ans=r"$1/3$",
        why=r"<p>由对称性 $N_x=N_y=N_z$，配合 $N_x+N_y+N_z=1$ 立刻得 $1/3$，不必积分。这是教材 1.3 要求证明的结论。</p>",
        tag=("第一章 · 退磁因子", P1),
    ),
    dict(
        q=r"垂直板面均匀磁化的大薄片，板内磁感应强度 $B=$ [[1]]。",
        ans=r"$0$",
        why=r"<p>$N=1\Rightarrow H_d=-M\Rightarrow B=\mu_0(H_d+M)=0$。表面磁极产生的反向场恰好把 $M$ 的贡献抵消干净。</p>",
        tag=("第一章 · 退磁场", P1),
    ),
    dict(
        q=r"平均磁路长 $l$ 的圆环上开宽 $l_g$ 的窄气隙，其退磁因子约为 $N=$ [[1]]。",
        ans=r"$l_g/l$（严格写 $l_g/(l_g+l_i)$）",
        why=r"<p>气隙占比就是退磁因子，这是 1.4 题的结论 $H_d=-M\,l_g/(l_g+l_i)$。窄气隙时 $l_g\ll l_i$，近似成 $l_g/l$ 足够。</p>",
        tag=("第一章 · 缺口环", P1),
    ),
    dict(
        q=r"铁磁体失去自发磁化、转变为顺磁体的临界温度称为 [[1]]。",
        ans=r"居里温度 $T_C$",
        why=r"<p>反铁磁对应的是奈耳温度 $T_N$；亚铁磁同样是 $T_C$，但转变后仍可能残留磁矩。三个温度别混。</p>",
        tag=("第一章 · 特征温度", P1),
    ),
    dict(
        q=r"电子自旋的 $g$ 因子约为 [[1]]，玻尔磁子 $\mu_B=$ [[2]] J/T。",
        ans=r"$g\approx2$（2.0023）；$\mu_B=9.27\times10^{-24}$",
        why=r"<p>$g=2$ 来自狄拉克方程，实验值 2.0023（量子电动力学修正）；$\mu_B=e\hbar/2m_e$。这两个数在第二章每一道计算里都要用到。</p>",
        tag=("第二章 · 基本常数", P2),
    ),
    dict(
        q=r"Nd$^{3+}$ 的基态为 4f$^3$，由洪德规则定出 $S=3/2$、$L=6$，则 $J=$ [[1]]。",
        ans=r"$9/2$",
        why=r"<p>4f 壳层未过半满（3 < 7），$J=|L-S|=6-1.5=4.5$。若超过半满则 $J=L+S$——Dy$^{3+}$（4f$^9$）就是 $5+2.5=7.5$。</p>",
        tag=("第二章 · 洪德规则", P3),
    ),
    dict(
        q=r"Fe$_7$Co$_3$ 合金的平均原子磁矩约为 [[1]] $\mu_B$，它是 Slater-Pauling 曲线的 [[2]]。",
        ans=r"$2.5$；极大值（峰）",
        why=r"<p>峰值位置对应 $\uparrow$ 自旋副带刚好填满。纯 Fe 是 2.2、纯 Co 是 1.7，都在峰的两侧，所以「加 Co 一开始涨、后来跌」。</p>",
        tag=("第二章 · Slater-Pauling", P6),
    ),
]

CONCEPTS = [
    dict(
        q="磁极化强度 $J$",
        sol=r"""<p><b>定义</b>：$J=\mu_0M$，表示单位体积磁矩在真空磁导率下的换算量，SI 单位为 T（特斯拉）。<b>（2 分）</b></p>
<p><b>关系</b>：与 $M$ 描述同一磁化状态，只是单位制口径不同；代入基本式得 $B=\mu_0H+J$，即总磁感由「外加场部分」与「材料极化部分」叠加而成。<b>（1 分）</b></p>
<p><b>用途</b>：工程磁路计算、永磁材料牌号常用 $J$–$H$ 曲线，因为 $J$ 与 $B$ 只差 $\mu_0H$，在气隙处可直接换算。<b>（1 分）</b></p>""",
        tag=("第一章 · 基本量", P1),
    ),
    dict(
        q="退磁因子 $N$",
        sol=r"""<p><b>定义</b>：$H_d=-NM$，$N$ 是无量纲张量，主轴系下为对角阵，把「磁化强度」线性映射成「内部反向场」。<b>（1 分）</b></p>
<p><b>只由形状决定</b>：$H_d$ 是表面磁极 $\sigma_m=\mathbf M\cdot\mathbf n$ 在全空间积分的几何结果，磁极分布只与表面取向有关，与 $M$ 的大小无关。<b>（1.5 分）</b></p>
<p><b>守恒式</b>：$N_x+N_y+N_z=1$，源于 $\nabla\cdot\mathbf H=-\nabla\cdot\mathbf M$ 与边界条件。三种极端形状：球 $1/3$、垂直薄片 $1$、长棒沿轴 $0$。<b>（1.5 分）</b></p>""",
        tag=("第一章 · 退磁场", P1),
    ),
    dict(
        q="磁滞损耗 $W_h$",
        sol=r"""<p><b>定义</b>：磁化一个完整循环，单位体积外场做的净功 $W_h=\oint B\,\mathrm{d}H$，数值等于 $B$–$H$ 回线面积，单位 J/m³。<b>（2 分）</b></p>
<p><b>来源</b>：畴壁的不可逆位移（巴克豪森跳跃）与畴转动滞后，能量最终以热的形式耗散，与涡流损耗是两回事（后者来自感生电流，靠提高电阻率、叠片压制）。<b>（1 分）</b></p>
<p><b>工程含义</b>：软磁要求回线窄（$H_c$ 小、面积小）；硬磁则希望回线「胖」，因为 $(BH)_{\max}$ 才代表可用的磁能。<b>（1 分）</b></p>""",
        tag=("第一章 · 磁滞回线", P1),
    ),
    dict(
        q="轨道角动量的冻结",
        sol=r"""<p><b>现象</b>：3d 离子的实测磁矩几乎只由自旋贡献，轨道磁矩「像被冻住一样」不再随外场取向，$g\approx2$。<b>（1 分）</b></p>
<p><b>机理</b>：3d 电子裸露在配位场中，晶场劈裂（$10^3$–$10^4$ K）远大于自旋-轨道耦合（$10^2$ K），$L$ 不再是好量子数，本征态是 $L_z$ 的叠加，$\langle L_z\rangle\approx0$。<b>（2 分）</b></p>
<p><b>判据与表现</b>：只有三重简并（$T_{1g}$、$T_{2g}$）基态才保留部分轨道贡献；$A_{2g}$、$E_g$ 基态完全冻结。表现为 $\mu_{\rm eff}$ 用 $2\sqrt{S(S+1)}$ 描述、基本不随温度变、磁各向异性由晶场（而非轨道）给出。<b>（1 分）</b></p>""",
        tag=("第二章 · 轨道冻结", P5),
    ),
    dict(
        q="朗德因子 $g_J$",
        sol=r"""<p><b>定义</b>：是 $L$ 与 $S$ 耦合成 $J$ 后，总磁矩与总角动量之比：</p>
<p>$$g_J=1+\frac{J(J+1)+S(S+1)-L(L+1)}{2J(J+1)},\qquad \mu=g_J\sqrt{J(J+1)}\,\mu_B$$</p>
<p>它把「轨道贡献占多少」量化成一个数。<b>（2 分）</b></p>
<p><b>物理意义</b>：纯轨道（$S=0$）$g=1$；纯自旋（$L=0$）$g=2$；实际离子介于两者之间，$g_J$ 就是「轨道贡献占多少」的度量。<b>（1 分）</b></p>
<p><b>用法</b>：稀土离子算磁矩先定 $S$、$L$、$J$，再代 $g_J$；$L=0$ 的 Gd$^{3+}$、Eu$^{2+}$ 退化为 $2\sqrt{S(S+1)}$，与 3d 的自旋式同形。<b>（1 分）</b></p>""",
        tag=("第二章 · 朗德因子", P3),
    ),
    dict(
        q="Slater-Pauling 曲线",
        sol=r"""<p><b>是什么</b>：3d 合金的平均原子磁矩 $\bar\mu$ 随平均外层电子数 $Z$ 变化的折线，形如两段斜率 $\pm1$ 的直线。<b>（1.5 分）</b></p>
<p><b>怎么来</b>：交换作用把 d 带劈成 $\uparrow$、$\downarrow$ 两个副带。电子自低而高填充：填 $\uparrow$ 带每个 $+1\,\mu_B$，$\uparrow$ 带满后填 $\downarrow$ 带每个 $-1\,\mu_B$。<b>（1.5 分）</b></p>
<p><b>关键点</b>：峰值在 Fe$_7$Co$_3$（$Z\approx26.3$，$\bar\mu\approx2.5\,\mu_B$），即 $\uparrow$ 带刚好填满处；Ni–Cu 段 $\bar\mu=0.6-x$，到 $x=0.6$ 磁矩消失。<b>（1 分）</b></p>""",
        tag=("第二章 · 合金磁性", P6),
    ),
]

CALCS = [
    dict(
        q=r"""<p>一小磁铁可视为磁偶极子。在其垂直平分线（赤道）方向、距中心 $R=0.20$ m 处，测得磁场强度 $H=4.0\times10^{3}$ A/m。</p>
<p>(1) 求该磁铁的磁矩 $m_m$ 与磁偶极矩 $j_m$；<br>(2) 同一距离处、轴线方向的 $H$ 为多少？<br>(3) 若把测点移到赤道上 $R=0.40$ m 处，$H$ 变为多少？</p>""",
        sol=r"""<p><b>(1) 用赤道式反解</b>（4 分）</p>
<p>赤道方向 $H=\dfrac{m_m}{4\pi R^{3}}$，故</p>
<p>$$m_m=4\pi R^{3}H=4\pi\times(0.20)^{3}\times4.0\times10^{3}=4\pi\times8.0\times10^{-3}\times4.0\times10^{3}\approx4.0\times10^{2}\ \mathrm{A\cdot m^{2}}$$</p>
<p>$$j_m=\mu_0m_m=4\pi\times10^{-7}\times4.02\times10^{2}\approx5.05\times10^{-4}\ \mathrm{Wb\cdot m}$$</p>
<p><b>(2) 轴线是赤道的 2 倍</b>（4 分）</p>
<p>$$H_{\text{轴}}=\frac{2m_m}{4\pi R^{3}}=2\times4.0\times10^{3}=8.0\times10^{3}\ \text{A/m}$$</p>
<p><b>(3) 按 $1/R^{3}$ 缩放</b>（4 分）</p>
<p>$$R:\ 0.20\to0.40\ \text{m}\ \Rightarrow\ H'=\frac{H}{2^{3}}=\frac{4.0\times10^{3}}{8}=5.0\times10^{2}\ \text{A/m}$$</p>
<p class="kv"><b>易错</b>：把赤道式当轴线式（差 2 倍）；求完 $m_m$ 忘乘 $\mu_0$ 得 $j_m$；按 $1/R^{2}$ 缩放（那是点电荷，偶极子是 $1/R^{3}$）。</p>""",
        tag=("第一章 · 偶极远场", P1),
    ),
    dict(
        q=r"""<p>一钕铁硼永磁环的平均磁路长 $l=50$ mm，其上开一条宽 $l_g$ 的窄气隙。取磁化强度 $M=8.0\times10^{5}$ A/m，并近似认为 $M$ 不随气隙改变（刚磁近似）。</p>
<p>(1) $l_g=0.5$ mm 时，求退磁因子 $N$、环内退磁场 $H_d$、气隙磁场 $H_g$ 与气隙磁感 $B_g$；<br>(2) $l_g$ 扩到 $5$ mm，重算 $B_g$，求相对下降百分比；<br>(3) $l_g=25$ mm 时 $B_g$ 还剩多少？据此说明永磁器件为什么追求闭合磁路。</p>""",
        sol=r"""<p><b>(1) $N=l_g/l$，三式联立</b>（4 分）</p>
<p>$$N=\frac{0.5}{50}=0.010$$</p>
<p>$$H_d=-NM=-0.010\times8.0\times10^{5}=-8.0\times10^{3}\ \text{A/m}$$</p>
<p>由 $\oint\mathbf H\cdot\mathrm d\mathbf l=0$（$H_i l_i+H_g l_g=0$）与法向 $B$ 连续，得 $H_g=(1-N)M$：</p>
<p>$$H_g=0.990\times8.0\times10^{5}=7.92\times10^{5}\ \text{A/m},\qquad B_g=\mu_0H_g=1.257\times10^{-6}\times7.92\times10^{5}\approx0.995\ \text{T}$$</p>
<p><b>(2) 气隙加倍十倍</b>（4 分）</p>
<p>$$N=\frac{5}{50}=0.10,\quad H_g=0.90\times8.0\times10^{5}=7.2\times10^{5}\ \text{A/m},\quad B_g\approx0.905\ \text{T}$$</p>
<p>相对下降 $\dfrac{0.995-0.905}{0.995}\approx9.1\%$——气隙体积只占 10%，却吃掉了近一成磁通。</p>
<p><b>(3) 半开环</b>（4 分）</p>
<p>$$N=\frac{25}{50}=0.50,\quad H_g=0.50\times8.0\times10^{5}=4.0\times10^{5}\ \text{A/m},\quad B_g\approx0.503\ \text{T}$$</p>
<p>只剩一半。原因是气隙磁阻 $R_g=l_g/(\mu_0S)$ 与铁芯磁阻相差 $\mu_r\sim10^{3}$ 倍，磁动势几乎全降在气隙上；气隙越宽，工作点沿退磁曲线越往下滑（本题用刚磁近似，真实永磁 $B$ 还要再低一截）。所以永磁体要「短而粗」、磁路要尽量闭合。</p>""",
        tag=("第一章 · 磁路与缺口环", P1),
    ),
    dict(
        q=r"""<p>Dy$^{3+}$ 的电子组态为 4f$^{9}$。</p>
<p>(1) 用洪德规则定出 $S$、$L$、$J$；<br>(2) 计算朗德因子 $g_J$；<br>(3) 求基态理论磁矩 $\mu$（以 $\mu_B$ 为单位）；<br>(4) 与自旋式 $2\sqrt{S(S+1)}$ 比较，说明为什么稀土必须用 $g_J$ 式。</p>""",
        sol=r"""<p><b>(1) 先填满 7 个轨道，再回头填自旋向下的</b>（4 分）</p>
<p>4f 有 7 条轨道。9 个电子：前 7 个各占一条、自旋同向（$m_l=3,2,1,0,-1,-2,-3$）；余下 2 个填 $m_l=3,\,2$。</p>
<p>$$S=\frac{7-2}{2}=\frac{5}{2},\qquad L=\sum m_l=(3+2+1+0-1-2-3)-(3+2)=5$$</p>
<p>4f 超过半满（9 > 7），取 $J=L+S$：</p>
<p>$$J=5+\frac{5}{2}=\frac{15}{2}$$</p>
<p><b>(2) 代入 $g_J$ 公式</b>（4 分）</p>
<p>$J(J+1)=7.5\times8.5=63.75$，$S(S+1)=2.5\times3.5=8.75$，$L(L+1)=5\times6=30$。</p>
<p>$$g_J=1+\frac{63.75+8.75-30}{2\times63.75}=1+\frac{42.5}{127.5}=1.333$$</p>
<p><b>(3) 总磁矩</b>（2 分）</p>
<p>$$\mu=g_J\sqrt{J(J+1)}\,\mu_B=1.333\times\sqrt{63.75}\,\mu_B=1.333\times7.984\,\mu_B\approx10.6\,\mu_B$$</p>
<p>实验值 10.6 $\mu_B$，吻合到三位有效数字。</p>
<p><b>(4) 对照</b>（2 分）</p>
<p>$$2\sqrt{S(S+1)}=2\sqrt{8.75}=5.92\ \mu_B$$</p>
<p>只有实测的 56%。4f 被 $5s^25p^6$ 屏蔽，晶场弱、轨道角动量没被冻结，轨道贡献（$g_J-2\neq0$ 的那部分）不可丢；3d 恰好相反，$L$ 被晶场锁死，用 10.6 这种 $g_J$ 式反而全错。</p>""",
        tag=("第二章 · 洪德规则与朗德因子", P3),
    ),
    dict(
        q=r"""<p>Ni$_{1-x}$Cu$_x$ 合金的平均原子磁矩近似满足 $\bar\mu(x)=(0.60-x)\,\mu_B$。</p>
<p>(1) 求 $x=0.30$ 时的 $\bar\mu$，并与纯 Ni（$0.60\,\mu_B$）比较；<br>(2) 求磁矩消失的临界成分 $x_c$；<br>(3) 用刚带模型解释斜率为什么是 $-1$；<br>(4) 若把 Cu 换成 Co（Fe$_{1-x}$Co$_x$ 上升段），斜率为什么变成 $+1$？峰值落在哪？</p>""",
        sol=r"""<p><b>(1) 直接代入</b>（2 分）</p>
<p>$$\bar\mu=0.60-0.30=0.30\ \mu_B$$</p>
<p>正好是纯 Ni 的一半。</p>
<p><b>(2) 令 $\bar\mu=0$</b>（2 分）</p>
<p>$$x_c=0.60,\quad\text{即 Ni}_{0.4}\text{Cu}_{0.6}$$</p>
<p><b>(3) $\downarrow$ 副带在吸电子</b>（4 分）</p>
<p>Cu 的 3d 带是满的（$3d^{10}$），每个 Cu 只向 d 带贡献 1 个导电电子。Ni 一侧 $\uparrow$ 副带早已填满，新来的电子只能进 $\downarrow$ 副带，每个抵消 $1\,\mu_B$，所以斜率恰好 $-1$，且在 $x_c$ 处磁矩归零（强铁磁→顺磁的量子临界点附近）。</p>
<p><b>(4) 换到 Fe–Co 段</b>（4 分）</p>
<p>Fe 的 $\uparrow$ 副带还没填满，Co 带来的电子进的是 $\uparrow$ 带，每个加 $1\,\mu_B$，斜率 $+1$。当 $\uparrow$ 带填满（$Z\approx26.3$，即 Fe$_7$Co$_3$）斜率翻成 $-1$，曲线在这里取极大 $\bar\mu\approx2.5\,\mu_B$。一条曲线两段斜率，本质是「先填 $\uparrow$、后填 $\downarrow$」的填空顺序。</p>""",
        tag=("第二章 · Slater-Pauling", P6),
    ),
]

ESSAYS = [
    dict(
        q="为什么 3d 过渡金属离子的磁矩要用自旋式 $2\\sqrt{S(S+1)}$，而 4f 稀土离子要用 $g_J\\sqrt{J(J+1)}$？请从晶场与自旋-轨道耦合的竞争出发解释，并指出两式的适用边界。",
        sol=r"""<p><b>① 同一个出发点</b>：总磁矩的一般式是 $\mu=g\sqrt{J(J+1)}\mu_B$，两式的差别只在于「哪个角动量还是好量子数」。<b>（1 分）</b></p>
<p><b>② 3d：晶场赢</b>。3d 轨道直接暴露在配位场里，晶场劈裂 $10^{3}$–$10^{4}$ K，远大于自旋-轨道耦合 $10^{2}$ K。晶场把 $L$ 的不同取向劈开并锁定，$\langle L_z\rangle\to0$（轨道冻结），$J$ 失去意义，剩下的自由量只有 $S$，于是 $\mu\approx2\sqrt{S(S+1)}\mu_B$，$g\approx2$。<b>（2 分）</b></p>
<p><b>③ 4f：自旋-轨道耦合赢</b>。4f 半径仅约 0.03 nm，被 $5s^25p^6$ 屏蔽，晶场只有 $10^{2}$ K，小于自旋-轨道耦合 $10^{3}$ K。$L$ 与 $S$ 先耦合成 $J$，$J$ 仍是好量子数，必须用 $g_J\sqrt{J(J+1)}$。<b>（2 分）</b></p>
<p><b>④ 边界</b>：判据是「晶场劈裂 vs 自旋-轨道耦合」的量级比，不是元素周期表的位置。3d 中 $T_{1g}$、$T_{2g}$ 基态（如 Co$^{2+}$ 八面体）保留部分轨道贡献，实测 $\mu$ 高于自旋式；4f 中 Sm$^{3+}$、Eu$^{3+}$ 因 $J$ 多重态间隔小、室温下有热布居，也与理论有偏差。强场低自旋情形还要先判自旋态再套公式。<b>（2 分）</b></p>""",
        tag=("第二章 · 冻结与两套公式", P4),
    ),
    dict(
        q="铁磁体被磁化后，内部为什么会出现退磁场？退磁因子为什么只与几何形状有关？请用球、薄片、长棒三个极端说明，并解释为什么「闭合成环」能消除退磁场。",
        sol=r"""<p><b>① 来源</b>：均匀磁化在表面留下磁极，面磁荷密度 $\sigma_m=\mathbf M\cdot\mathbf n$。这些磁极在体内产生的场与 $\mathbf M$ 反向，记作 $H_d=-NM$，所以叫「退」磁场——它削弱外场对材料的实际作用，内场 $H_{\rm in}=H_{\rm app}-NM$。<b>（2 分）</b></p>
<p><b>② 只与形状有关</b>：$H_d$ 是磁极分布在体内某点的几何积分，磁极的位置、密度分布只由表面取向（即 $\mathbf M$ 与法线的夹角）决定；$M$ 变化时磁极按比例缩放，场也按比例缩放，比值 $N$ 与 $M$ 无关。三个主轴满足 $N_x+N_y+N_z=1$。<b>（2 分）</b></p>
<p><b>③ 三个极端</b>：球 $N=1/3$（三向对称）；垂直板面磁化的薄片 $N=1$，$H_d=-M$，板内 $B=0$；长棒沿长轴 $N\to0$（磁极相距最远、张角最小），垂直方向 $N\to1/2$。<b>（2 分）</b></p>
<p><b>④ 闭环</b>：环内磁力线沿圆周闭合，表面不出现自由磁极（$\mathbf M\cdot\mathbf n=0$），$N=0$、$H_d=0$。这就是测 $B$–$H$ 曲线必须用环形或 Epstein 方圈样品的原因；一旦开气隙，$N=l_g/(l_g+l_i)$，退磁场立刻出现。<b>（1 分）</b></p>""",
        tag=("第一章 · 退磁场", P1),
    ),
    dict(
        q="说明 $B$–$H$ 磁滞回线上 $B_s$、$B_r$、$H_c$ 三个特征量的物理含义，以及它们与回线面积的关系。为什么软磁与硬磁对这些量的要求几乎相反？各举一个应用。",
        sol=r"""<p><b>① 三个量</b>：$B_s$ 饱和磁感应强度——畴全部转到外场方向后的极限，由 $M_s$ 决定，是材料的「上限」；$B_r$ 剩磁——外场回零后仍保留的磁感，反映畴转回的可逆程度与各向异性；$H_c$ 矫顽力——使 $B$ 归零所需的反向场，反映畴壁被缺陷、夹杂、应力钉扎的强弱。<b>（2.5 分）</b></p>
<p><b>② 面积</b>：$W_h=\oint B\,\mathrm dH$ 是每循环单位体积的磁滞损耗，回线越「胖」面积越大。它由 $H_c$ 与 $B_r$ 共同圈定，不是单看某一个量。<b>（1.5 分）</b></p>
<p><b>③ 为什么相反</b>：软磁的使命是「高效换向」——每秒几十上百次磁化，损耗必须小，所以要求 $H_c$ 极小（< 10 A/m）、$\mu$ 高、$B_s$ 高、回线窄而陡；硬磁的使命是「一经磁化就咬住不放」——要求 $H_c$ 极大（$10^{5}$ A/m 量级）、$B_r$ 高、回线宽，$(BH)_{\max}$ 才大。同一个面积，对软磁是损耗，对硬磁是储能。<b>（2 分）</b></p>
<p><b>④ 应用</b>：软磁——硅钢片做变压器铁芯、坡莫合金做互感器、MnZn 铁氧体做高频磁芯；硬磁——钕铁硼做电机与扬声器永磁体、钐钴用于高温场合。<b>（1 分）</b></p>""",
        tag=("第一章 · 磁滞与软硬磁", P1),
    ),
    dict(
        q="用能带（刚带）模型解释 Slater-Pauling 曲线为什么是两段斜率 $\\pm1$ 的折线。峰值为什么落在 Fe$_7$Co$_3$ 而不是纯 Fe 或纯 Co？这条曲线在哪些区域会失效？",
        sol=r"""<p><b>① 能带前提</b>：铁磁 3d 金属中，交换作用把 d 带劈成 $\uparrow$、$\downarrow$ 两个副带，能量错开约 1 eV（远大于 $k_BT$），电子按能量从低到高填充。<b>（1.5 分）</b></p>
<p><b>② 两段斜率</b>：磁矩等于两副带电子数之差 $\mu=(n_\uparrow-n_\downarrow)\mu_B$。当 $\uparrow$ 带未满时，新增电子进 $\uparrow$ 带，$\mu$ 每个 $+1$；$\uparrow$ 带填满后，新增电子只能进 $\downarrow$ 带，每个 $-1$。所以 $\bar\mu(Z)$ 是两条斜率 $\pm1$ 的直线，转折点就是 $\uparrow$ 带刚好填满的成分。<b>（2 分）</b></p>
<p><b>③ 峰值位置</b>：Fe 的 $\uparrow$ 带还没满（纯 Fe 2.2 $\mu_B$ 低于峰值的 2.5），加 Co 相当于往 $\uparrow$ 带继续塞电子，磁矩还能涨；到 Fe$_7$Co$_3$（$Z\approx26.3$）$\uparrow$ 带填满，再往 Co、Ni 方向加电子只能进 $\downarrow$ 带，磁矩掉到 Co 的 1.7、Ni 的 0.6。峰在「带容量刚好用尽」处，与元素本身磁性强弱无关。<b>（2 分）</b></p>
<p><b>④ 失效区</b>：远离 Fe–Co–Ni 段时，Cr、V、Mn 侧出现反铁磁耦合，$\uparrow$、$\downarrow$ 带的概念要换成自旋密度波；fcc/bcc 结构变化会改变带填充数，曲线出现分叉；强关联体系（如部分 Heusler 合金、半金属）以及非晶、稀磁半导体都不服从这条经验规律。<b>（1.5 分）</b></p>""",
        tag=("第二章 · 合金磁性", P6),
    ),
]

PARTS = [
    dict(no="一", pid="p1", name="单项选择题", rule="15 小题，每题 2 分，共 30 分", hint="每题只有一个正确选项。", kind="choice", items=CHOICES),
    dict(no="二", pid="p2", name="填空题", rule="10 小题，每题 2 分，共 20 分", hint="把答案写在横线上，公式与单位都要写全。", kind="blank", items=BLANKS),
    dict(no="三", pid="p3", name="名词解释", rule="6 小题，每题 4 分，共 24 分", hint="每个名词写出定义、关键关系、一句补充即可。", kind="concept", items=CONCEPTS),
    dict(no="四", pid="p4", name="计算题", rule="4 小题，每题 12 分，共 48 分", hint="写出所用公式、代入过程与单位，只给答案不给分。", kind="calc", items=CALCS),
    dict(no="五", pid="p5", name="简答题", rule="4 小题，每题 7 分，共 28 分", hint="按要点分条作答，先给判断再给理由。", kind="essay", items=ESSAYS),
]


# ============================================================ 渲染

def tag_html(tag):
    name, url = tag
    return '<a class="qt" href="%s">%s</a>' % (url, name)


def ans_block(score, body, extra=""):
    return ('<div class="ans"><div class="ans-h">%s</div>'
            '<div class="ans-b">%s%s</div></div>') % (score, body, extra)


def render_choice(i, it):
    opts = []
    for k, o in enumerate(it["opts"]):
        opts.append('<button class="opt" data-i="%d"><b>%s</b><span>%s</span></button>'
                    % (k, "ABCD"[k], o))
    return """<article class="q" data-kind="choice" data-ans="%d">
  <div class="q-h"><span class="qn">%d</span><span class="sc">2 分</span>%s<button class="tog">解析</button></div>
  <div class="q-b">%s</div>
  <div class="opts">%s</div>
  %s
</article>""" % (it["ans"], i, tag_html(it["tag"]), it["q"], "".join(opts),
                 ans_block("正确答案 " + "ABCD"[it["ans"]], it["why"]))


def render_blank(i, it):
    ans_html = '<p>标准答案：%s</p>' % it["ans"]
    return """<article class="q" data-kind="blank">
  <div class="q-h"><span class="qn">%d</span><span class="sc">2 分</span>%s<button class="tog">解析</button></div>
  <div class="q-b">%s</div>
  %s
</article>""" % (i, tag_html(it["tag"]), it["q"], ans_block("参考答案", ans_html + it["why"]))


def render_text(i, it, kind, score):
    qbody = it["q"]
    if kind == "concept":
        qbody = '<span class="term">%s</span>' % qbody
    return """<article class="q" data-kind="%s">
  <div class="q-h"><span class="qn">%d</span><span class="sc">%s</span>%s<button class="tog">解析</button></div>
  <div class="q-b">%s</div>
  %s
</article>""" % (kind, i, score, tag_html(it["tag"]), qbody, ans_block("评分要点", it["sol"]))


def build_body():
    out = []
    for part in PARTS:
        items = []
        for i, it in enumerate(part["items"], 1):
            if part["kind"] == "choice":
                items.append(render_choice(i, it))
            elif part["kind"] == "blank":
                items.append(render_blank(i, it))
            elif part["kind"] == "concept":
                items.append(render_text(i, it, "concept", "4 分"))
            elif part["kind"] == "calc":
                items.append(render_text(i, it, "calc", "12 分"))
            else:
                items.append(render_text(i, it, "essay", "7 分"))
        out.append("""<section class="part" id="%s">
  <div class="part-h"><span class="pn">%s</span><h2>%s</h2><span class="rule">%s</span></div>
  <p class="phint">%s</p>
  %s
</section>""" % (part["pid"], part["no"], part["name"], part["rule"], part["hint"], "".join(items)))
    return "\n".join(out)


CSS = r"""
:root{--rain:#4A6FA5;--rain-soft:#ECF1F8;--cream:#F8F6F1;--card:#fff;--surface:#FDFCF9;
--ink:#22303F;--ink-soft:#5B6B7C;--line:#E4E0D8;--glow:#E8833A;--glow-soft:#FDF2E7;
--ok:#0F9D6E;--bad:#DC2626;--radius:16px}
*{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);font-size:15px;line-height:1.8;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:880px;margin:0 auto;padding:0 20px 90px}

/* 顶栏 */
.bar{position:sticky;top:0;z-index:40;background:rgba(248,246,241,.95);backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line)}
.bar-in{max-width:880px;margin:0 auto;padding:9px 20px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.back{font-weight:600;font-size:14px;color:var(--ink);text-decoration:none;white-space:nowrap}
.back:hover{color:var(--rain)}
.timer{font-variant-numeric:tabular-nums;font-weight:600;font-size:15px;color:var(--rain);
  background:var(--rain-soft);border:1px solid #D7E3F1;border-radius:8px;padding:2px 10px}
.timer.low{color:var(--bad);background:#FDF0F0;border-color:#F5CFCF}
.prog{font-size:12.5px;color:var(--ink-soft);margin-left:auto;white-space:nowrap}
.btn{font:inherit;font-size:13px;padding:4px 12px;border-radius:8px;border:1px solid var(--line);
  background:var(--card);color:var(--ink);cursor:pointer;white-space:nowrap}
.btn:hover{border-color:#C9D6E6;background:#F7FAFD}
.btn.on{background:var(--rain);border-color:var(--rain);color:#fff}

/* 卷头 */
header.hd{padding:34px 0 4px}
.course{display:inline-block;font-size:12.5px;color:var(--rain);background:var(--rain-soft);
  border:1px solid #D7E3F1;padding:3px 11px;border-radius:99px;margin-bottom:12px}
h1{font-size:28px;line-height:1.35;margin:0 0 10px;font-weight:600;letter-spacing:-.3px;
  border-left:4px solid var(--rain);padding-left:14px}
.lead{font-size:15.5px;color:var(--ink-soft);margin:0 0 16px}
.meta{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.meta span{font-size:13px;color:var(--ink);background:var(--card);border:1px solid var(--line);
  border-radius:99px;padding:4px 13px}
.meta b{color:var(--rain);font-weight:600}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
  padding:16px 20px;margin:16px 0;box-shadow:0 1px 3px rgba(34,48,63,.04)}
.card h3{font-size:14px;margin:0 0 8px;font-weight:600;color:var(--ink)}
.card p{font-size:14px;color:var(--ink-soft);margin:0 0 8px}
.card p:last-child{margin-bottom:0}
.dist{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-top:10px}
.dist div{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:9px 12px}
.dist .dn{font-size:13px;font-weight:600;color:var(--ink)}
.dist .dd{font-size:12.5px;color:var(--ink-soft)}

/* 大题 */
section.part{margin:34px 0 0}
.part-h{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;
  border-bottom:2px solid var(--rain);padding-bottom:8px}
.pn{font-size:15px;font-weight:600;color:#fff;background:var(--rain);border-radius:7px;
  padding:1px 9px;line-height:1.6}
.part-h h2{font-size:18px;margin:0;font-weight:600}
.rule{font-size:13px;color:var(--ink-soft);margin-left:auto}
.phint{font-size:13px;color:var(--ink-soft);margin:9px 0 4px}

/* 单题 */
.q{padding:13px 0 3px;border-bottom:1px dashed var(--line)}
.q:last-child{border-bottom:none}
.q-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:7px}
.qn{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;
  background:var(--rain-soft);color:var(--rain);border-radius:7px;font-size:13px;font-weight:600;
  padding:0 6px;font-variant-numeric:tabular-nums}
.sc{font-size:12px;color:var(--ink-soft);background:var(--surface);border:1px solid var(--line);
  border-radius:99px;padding:1px 8px;white-space:nowrap}
.qt{font-size:11.5px;color:var(--rain);background:#F5F8FC;border:1px solid #DCE7F4;
  border-radius:99px;padding:1px 9px;text-decoration:none;white-space:nowrap}
.qt:hover{background:var(--rain-soft)}
.tog{margin-left:auto;font:inherit;font-size:12.5px;color:var(--ink-soft);background:none;
  border:1px solid var(--line);border-radius:99px;padding:1px 11px;cursor:pointer}
.tog:hover{color:var(--rain);border-color:#C9D6E6;background:#F7FAFD}
.q-b{font-size:15px;margin-bottom:12px}
.q-b p{margin:0 0 7px}
.term{font-weight:600;font-size:16px;border-bottom:2px solid var(--glow-soft);padding-bottom:1px}

.opts{margin:2px 0 6px}
.opt{display:flex;align-items:flex-start;gap:10px;width:100%;text-align:left;font:inherit;
  font-size:14.5px;background:var(--surface);border:1px solid var(--line);border-radius:10px;
  padding:6px 12px;margin:5px 0;color:var(--ink);cursor:pointer;transition:.12s}
.opt b{color:var(--rain);font-weight:600;flex:0 0 15px}
.opt:hover{border-color:#C9D6E6;background:#F7FAFD}
.opt.sel{border-color:var(--rain);background:var(--rain-soft)}
.opt.right{border-color:#9FDCC4;background:var(--ok,#0F9D6E);background:#EDF8F3}
.opt.right b{color:var(--ok)}
.opt.wrong{border-color:#F0B9B9;background:#FDF2F2}
.opt.wrong b{color:var(--bad)}

.blk{border:none;border-bottom:1.5px solid #B9C6D6;background:transparent;font:inherit;
  font-size:14.5px;color:var(--rain);font-weight:600;text-align:center;padding:0 6px;
  width:118px;max-width:100%;outline:none}
.blk:focus{border-bottom-color:var(--rain);background:#F7FAFD}

/* 答案 */
.ans{display:none;margin:8px 0 12px;background:#FCF9F3;border:1px dashed #DED3BF;
  border-radius:10px;padding:12px 15px}
.ans.on{display:block}
.ans-h{font-size:11.5px;font-weight:600;letter-spacing:.05em;color:#B8621F;margin-bottom:6px}
.ans-b{font-size:14px;line-height:1.85}
.ans-b p{margin:0 0 9px}
.ans-b p:last-child{margin-bottom:0}
.ans-b .kv{font-size:13.5px;color:var(--ink-soft);background:#F7F3EA;border-left:3px solid var(--glow);
  padding:7px 11px;border-radius:0 8px 8px 0;margin-top:9px}
.katex-display{margin:.55em 0}

/* 页脚 */
footer{margin:42px 0 0;padding-top:18px;border-top:1px solid var(--line);
  font-size:13px;color:var(--ink-soft)}
footer a{color:var(--rain);text-decoration:none}
footer p{margin:0 0 6px}

@media (max-width:620px){
  .wrap{padding:0 14px 70px}
  h1{font-size:22px}
  .rule{margin-left:0;width:100%}
  .prog{display:none}
  .blk{width:84px}
}

@media print{
  body{background:#fff;font-size:12.5pt}
  .bar{display:none}
  .wrap{max-width:none;padding:0 6mm}
  .card{box-shadow:none}
  .q{break-inside:avoid}
  .tog{display:none}
  .opt{background:#fff;break-inside:avoid}
  .ans{background:#fff;border:1px solid #ccc}
  .ans:not(.on){display:none!important}
  section.part{break-before:auto}
  a{color:inherit;text-decoration:none}
}
"""

JS = r"""
(function(){
  'use strict';
  var HAS = (typeof window.katex !== 'undefined') && (typeof window.renderMathInElement === 'function');
  var DELIMS = [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}];

  function math(node){
    if(!HAS || !node) return;
    try{ window.renderMathInElement(node,{delimiters:DELIMS,throwOnError:false}); }catch(e){}
  }

  /* 先把答案块摘下，页面首屏只渲染题目；展开时再单独渲染 */
  var boxes = [].slice.call(document.querySelectorAll('.ans'));
  var holders = boxes.map(function(n){
    var s=document.createElement('span'); s.className='ans-holder';
    n.parentNode.replaceChild(s,n); return {n:n,s:s};
  });
  math(document.body);
  holders.forEach(function(o){ o.s.parentNode.replaceChild(o.n,o.s); });

  function open(ans){
    if(!ans || ans.classList.contains('on')) return;
    ans.classList.add('on');
    math(ans);
    var art=ans.closest('.q');
    if(art && art.dataset.kind==='choice'){
      var idx=parseInt(art.dataset.ans,10);
      [].forEach.call(art.querySelectorAll('.opt'),function(o){
        var i=parseInt(o.dataset.i,10);
        if(i===idx) o.classList.add('right');
        else if(o.classList.contains('sel')) o.classList.add('wrong');
      });
    }
    var t=art&&art.querySelector('.tog'); if(t) t.textContent='收起';
  }
  function close(ans){
    ans.classList.remove('on');
    var art=ans.closest('.q'), t=art&&art.querySelector('.tog');
    if(t) t.textContent='解析';
  }

  document.addEventListener('click',function(e){
    var t=e.target.closest('.tog');
    if(t){
      var a=t.closest('.q').querySelector('.ans');
      if(a.classList.contains('on')) close(a); else open(a);
      return;
    }
    var o=e.target.closest('.opt');
    if(o){
      var sibs=o.parentNode.querySelectorAll('.opt');
      [].forEach.call(sibs,function(x){x.classList.remove('sel','right','wrong');});
      o.classList.add('sel');
      var art=o.closest('.q');
      if(art.querySelector('.ans').classList.contains('on')){
        var idx=parseInt(art.dataset.ans,10);
        [].forEach.call(sibs,function(x){
          if(parseInt(x.dataset.i,10)===idx) x.classList.add('right');
        });
        if(parseInt(o.dataset.i,10)!==idx) o.classList.add('wrong');
      }
      prog();
    }
  });

  /* 进度：选择已选 + 填空已填 */
  var TOTALOBJ = document.querySelectorAll('.opt[data-i="0"]').length + document.querySelectorAll('.blk').length;
  var progEl = document.getElementById('prog');
  function prog(){
    var n = document.querySelectorAll('.opt.sel').length;
    [].forEach.call(document.querySelectorAll('.blk'),function(i){ if(i.value.trim()) n++; });
    if(progEl) progEl.textContent = '已答 ' + n + ' / ' + TOTALOBJ;
  }
  document.addEventListener('input',function(e){
    if(e.target.classList && e.target.classList.contains('blk')) prog();
  });
  prog();

  /* 全部展开 */
  var all=document.getElementById('allbtn'), openAll=false;
  if(all) all.addEventListener('click',function(){
    openAll=!openAll;
    [].forEach.call(document.querySelectorAll('.ans'), openAll?open:close);
    all.classList.toggle('on',openAll);
    all.textContent = openAll?'收起全部解析':'显示全部解析';
  });

  /* 计时 */
  var TOTAL=120*60, KEY='exampaper:ch1:v1';
  var remain=TOTAL, running=false, endAt=0;
  var tEl=document.getElementById('timer'), tBtn=document.getElementById('tbtn');
  function save(){ try{ localStorage.setItem(KEY,JSON.stringify({r:remain,run:running,e:endAt})); }catch(e){} }
  function load(){
    try{
      var s=JSON.parse(localStorage.getItem(KEY)||'null');
      if(!s) return;
      remain=s.r; running=!!s.run; endAt=s.e||0;
      if(running){
        var left=Math.max(0,Math.round((endAt-Date.now())/1000));
        remain=left; if(left<=0) running=false;
      }
    }catch(e){}
  }
  function fmt(s){
    s=Math.max(0,s); var m=Math.floor(s/60), q=s%60;
    return (m<10?'0':'')+m+':'+(q<10?'0':'')+q;
  }
  function paint(){
    if(!tEl) return;
    tEl.textContent=fmt(remain);
    tEl.classList.toggle('low',remain<=600);
    if(tBtn) tBtn.textContent = running?'暂停':(remain===TOTAL?'开始计时':'继续');
  }
  if(tBtn) tBtn.addEventListener('click',function(){
    running=!running;
    if(running) endAt=Date.now()+remain*1000;
    save(); paint();
  });
  var reset=document.getElementById('rbtn');
  if(reset) reset.addEventListener('click',function(){
    running=false; remain=TOTAL; save(); paint();
  });
  load(); paint();
  setInterval(function(){
    if(!running) return;
    remain=Math.max(0,Math.round((endAt-Date.now())/1000));
    if(remain<=0){ running=false; save(); }
    paint();
  },500);
  window.addEventListener('beforeunload',save);

  /* #showall 直接全展开，便于检查与打印答案版 */
  if(location.hash==='#showall' && all) all.click();
})();
"""

HEAD = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>磁性物理 · 押题卷（A 卷）</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<style>%s</style>
</head>
<body>
<div class="bar"><div class="bar-in">
  <a class="back" href="index.html">← 磁性物理</a>
  <span class="timer" id="timer">120:00</span>
  <button class="btn" id="tbtn">开始计时</button>
  <button class="btn" id="rbtn">重置</button>
  <button class="btn" id="allbtn">显示全部解析</button>
  <button class="btn" onclick="window.print()">打印</button>
  <span class="prog" id="prog">已答 0</span>
</div></div>

<div class="wrap">
<header class="hd">
  <span class="course">磁性物理 · 第一章 – 第二章第五节</span>
  <h1>期末押题卷（A 卷）</h1>
  <p class="lead">按 6 个 PPT 的考点分布与教材八题改编，五大型共 39 题。建议闭卷限时做完，再逐题看解析。</p>
  <div class="meta">
    <span>满分 <b>150</b></span><span>限时 <b>120</b> 分钟</span>
    <span>共 <b>39</b> 题</span><span>覆盖 <b>7</b> 个知识模块</span>
  </div>
  <div class="card">
    <h3>怎么用这张卷子</h3>
    <p>1. 先点「开始计时」，闭卷作答；选择题点选项即可，填空题直接在横线上输入。</p>
    <p>2. 单题点「解析」看这一步的评分点；整卷对答案点「显示全部解析」，也可以直接打印（答案随当前展开状态一起打印）。</p>
    <p>3. 每题右上角的灰色标签可跳回对应知识点页面；做错的题建议回页面重看那一段，再回卷子重做。</p>
  </div>
  <div class="dist">
    <div><div class="dn">一、选择</div><div class="dd">15 题 × 2 分 = 30</div></div>
    <div><div class="dn">二、填空</div><div class="dd">10 题 × 2 分 = 20</div></div>
    <div><div class="dn">三、名词解释</div><div class="dd">6 题 × 4 分 = 24</div></div>
    <div><div class="dn">四、计算</div><div class="dd">4 题 × 12 分 = 48</div></div>
    <div><div class="dn">五、简答</div><div class="dd">4 题 × 7 分 = 28</div></div>
  </div>
</header>
""" % CSS

TAIL = """
<footer>
  <p>题目依据课程 PPT 与教材《磁性物理》第一章、第二章习题改编；配分按考点权重给出，不代表真实考试范围。</p>
  <p>本卷是独立试卷，答题记录不进 <a href="wrongbook.html">错题本</a>；想按知识点逐条重练，回 <a href="index.html">总览页</a> 各页的习题与闪卡。</p>
  <p style="color:#8A94A3;font-size:12px">生成于 __DATE__</p>
</footer>
</div>
<script src="vendor/katex/katex.min.js"></script>
<script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>__JS__</script>
</body>
</html>
"""


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT, help="输出 HTML 路径（默认 ./study-pages/exam.html）")
    args = ap.parse_args()
    OUT = os.path.abspath(args.out)

    body = build_body()
    html = HEAD + body + TAIL
    html = html.replace("__JS__", JS)
    html = html.replace("__DATE__", datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    # 填空题占位符换输入框
    idx = [0]

    def sub(_m):
        idx[0] += 1
        return '<input class="blk" type="text" autocomplete="off" aria-label="填空">'
    import re
    html = re.sub(r"\[\[\d+\]\]", sub, html)
    with io.open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("written:", OUT)
    print("bytes:", os.path.getsize(OUT))
    print("blanks:", idx[0])


if __name__ == "__main__":
    main()

# SALE 权重优化：最小数学复现与修复

独立重建 SALE arXiv v3 附录 D.2 的数学规划，审计自由权重的尺度退化。
这不是作者代码，不是 HST-Bench 结果复现，也没有模型调用。

## 研究来源与贡献归属

本项目源于 **《Scaling Small Agents Through Strategy Auctions》**，作者为 **Lisa Alazraki、William F. Shen、Yoram Bachrach、Akhil Mathur**，发表于 **ICML 2026**（PMLR 306:1706–1766）。[正式发表页面](https://proceedings.mlr.press/v306/alazraki26a.html) · [arXiv v3 全文](https://arxiv.org/html/2602.02751v3) · [BibTeX 引用](references.bib)。

原论文提出 **SALE（Strategy Auctions for Workload Efficiency）**。我们具体审计的是 **arXiv v3 附录 D.2 展示的权重优化模型**，D.3–D.4 提供相关上下文。正式会议链接用于标识论文出处；版本固定的 arXiv 链接用于标识本项目实际审计的公式。

| 归属 | 内容 |
|---|---|
| 原论文 | SALE 框架、展示的成本–价值评分与权重优化模型 |
| 本项目 | 合成输入上的无界反例、约束方案对照、单纯形约束下的有界性论证、可执行回归测试 |

新增约束是本项目的实验性修改，并非作者提供或认可的修复方案。本项目不是完整 SALE 系统复现。求职介绍时应同时交代论文来源与我们独立完成的审计工作。

## 运行

```sh
uv venv .venv --python 3.9
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python audit.py
.venv/bin/python -m unittest -v
```

输出 `results/report.json`、每种配置的 LP 模型和 CBC 日志。
每次执行会覆盖上述可再生结果。仅 Optimal 状态输出权重，不把无界求解器的变量残值当成解。

## 复现范围

每个候选的评分为 S=w_c*c-w_h*h-sum(w_j*g_j)。每个任务恰选一个候选，
big-M 将 z 绑定到所选评分，目标是最小化所有任务的最大 z。
Q、z、原始权重均显式设为自由变量，避免库默认非负界改变问题。

四组对照：

1. original：按展示公式，自由权重，M=10000。
2. nonnegative：只增加权重非负，说明单独限制符号不能消除尺度问题。
3. box：权重限制在 [-1,1]，保证尺度有界，但可能把成本系数学为负数。
4. simplex：权重非负且总和为 1，固定尺度并保留成本/价值的预期符号。

## 数学反例

四个候选的一位评审都打 3 分。只把该评审权重设为 k，其余权重为零。
于是所有候选 S=-3k。任选一个候选，令 z=Q=-3k。
未选候选的 big-M 约束也成立，因为所有候选与 z 的差均为零。
k 趋于正无穷，Q 趋于负无穷。因此存在合法输入使展示形式无界。
同一构造也满足非负权重限制。这是通用保证的反例，不证明作者实际数据必然无界。

## 修复为何有效

令带符号特征 f=(c,-h,-g_1,...)。单纯形约束下，S=w·f 是有限特征的凸组合，
因此位于所有特征的最小值与最大值之间。候选数量有限，目标有有限下界。
代码用特征全局范围 U-L 作为安全 big-M，避免为未受约束的权重假设固定大常数有效。

仅非负没有上界；仅规定某一个权重固定，也不自动限制其他权重。
box 修复数值有界性但不保证符号语义。simplex 同时固定尺度、限制符号，但仍有局限：
特征单位影响解；可能集中所有质量权重于单个评审；零成本权重允许忽略成本。
保留原 min-max 目标不意味着学到了实际成功率或最优成本策略。
这些是后续研究问题，当前项目不宣称解决。

## 实测记录

PuLP 3.3.0 / 附带 CBC：equal_judgments 上 original 与 nonnegative 均报告
Unbounded，box 最优值 -7，simplex 最优值 -3。box 的成本权重为 -1，
说明只修复尺度会允许“成本越大越优先”的评分。

distinct_scores 上原始形式曾被 CBC 报为 Infeasible，但解析构造
w_c=w_j=k、w_h=0 使两候选评分同时为 -2k，证明它实际可行且无界。
完整保留求解器日志与原始状态，不把该状态当成数学不可行的证据。
`report.json` 同时保存解析诊断。没有参与约束的零特征权重可能为 null。

## 求职表达（以实际执行报告为准）

项目定位：论文数学建模审计与可复现优化实验。
可展示的能力：从论文转写 MILP、构造可行下降方向、解释 big-M、设计约束对照、
保存模型与求解日志、用回归测试验证修复。
不可宣称：推翻整篇论文、复现作者模型收益、提高真实 Agent 成功率或降低线上成本。

## 来源与证据边界

- [论文 v3，附录 D.2–D.4](https://arxiv.org/html/2602.02751v3)
- [正式会议页面](https://proceedings.mlr.press/v306/alazraki26a.html)
- [作者数据仓库](https://github.com/facebookresearch/hst-bench)

2026-12-16 核查：公开仓库目录显示数据与补全脚本，未见权重优化实现。
未核查作者私有代码，未将本实现称为官方实现。原论文与数据的权利属于原作者。

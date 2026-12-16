# SALE 权重优化：最小数学复现与修复

SALE 根据成本和预估价值给候选 Agent 策略打分。论文附录 D.2 的权重优化模型没有限制权重的范围或总和，这留下了一个问题：在我们构造的输入上，只要不断放大评审权重，就能让目标值趋于负无穷，而选中的策略始终不变。优化分数变好了，路由决策却没有任何改善。

本项目用最小反例复现这个问题，并比较三种约束方案：只要求权重非负，目标仍然无界；将权重限制在 [-1,1]，虽然得到有限解，却允许成本权重为负；要求权重非负且总和为 1，则能保证目标有界，并保留成本与价值的预期符号。仓库提供数学证明、可运行实验和 7 项回归测试。

## 论文来源

**[Scaling Small Agents Through Strategy Auctions](https://proceedings.mlr.press/v306/alazraki26a.html)** — Lisa Alazraki、William F. Shen、Yoram Bachrach、Akhil Mathur。**ICML 2026**，PMLR 306:1706–1766。[arXiv v3 全文](https://arxiv.org/html/2602.02751v3) · [BibTeX 引用](references.bib)。

原论文提出 SALE（Strategy Auctions for Workload Efficiency）框架。我们实现了 **arXiv v3 附录 D.2 的权重优化模型**，并在此基础上构造无界反例、比较约束方案、证明单纯形约束下的有界性。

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
后续实验需要检验这些因素如何影响路由质量。

## 实测记录

PuLP 3.3.0 / 附带 CBC：equal_judgments 上 original 与 nonnegative 均报告
Unbounded，box 最优值 -7，simplex 最优值 -3。box 的成本权重为 -1，
说明只修复尺度会允许“成本越大越优先”的评分。

distinct_scores 上原始形式曾被 CBC 报为 Infeasible，但解析构造
w_c=w_j=k、w_h=0 使两候选评分同时为 -2k，证明它实际可行且无界。
完整保留求解器日志与原始状态，不把该状态当成数学不可行的证据。
`report.json` 同时保存解析诊断。没有参与约束的零特征权重可能为 null。

## 参考资料

- [论文 v3，附录 D.2–D.4](https://arxiv.org/html/2602.02751v3)
- [正式会议页面](https://proceedings.mlr.press/v306/alazraki26a.html)
- [作者数据仓库](https://github.com/facebookresearch/hst-bench)

当前实验使用合成输入隔离权重优化问题；修复方案在 HST-Bench 上的实际收益有待验证。仓库代码与文档采用 MIT 许可，原论文与数据保留各自的许可。

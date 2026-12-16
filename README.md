# SALE Routing Lab

**Reproducing and fixing an unbounded weight objective in SALE agent routing.**

[中文说明](README.zh-CN.md) · [Experiment report](results/report.json) · [Tests](test_audit.py)

SALE scores candidate agent strategies by cost and estimated value. In the weight-optimization formulation in Appendix D.2, the weights have no bounds or normalization. This leaves a loophole: on a constructed input, increasing a judge's weight drives the objective toward negative infinity while the selected strategy stays exactly the same. The optimization score improves without any change in the routing decision.

This project reproduces that failure with a minimal example and compares three ways to constrain the weights. Nonnegative weights still allow the objective to diverge. Bounding each weight makes the objective finite but permits negative cost weights. Requiring nonnegative weights that sum to one gives a bounded objective and preserves the intended cost–value signs. The repository includes the proof, runnable experiments, and seven regression tests.

## Paper behind the project

**[Scaling Small Agents Through Strategy Auctions](https://proceedings.mlr.press/v306/alazraki26a.html)** — Lisa Alazraki, William F. Shen, Yoram Bachrach, and Akhil Mathur. **ICML 2026**, PMLR 306:1706–1766. [arXiv v3](https://arxiv.org/html/2602.02751v3) · [BibTeX](references.bib).

The paper introduces SALE (Strategy Auctions for Workload Efficiency). We implement its weight-optimization formulation from **arXiv v3, Appendix D.2** and add counterexamples, constraint comparisons, and a boundedness proof for the simplex modification.

## Results at a glance

For a constructed four-candidate input with equal judge scores:

| Configuration | Observed CBC status | Objective | Interpretation |
|---|---|---:|---|
| Displayed formulation: free weights | Unbounded | — | Scale degeneracy |
| Nonnegative weights only | Unbounded | — | Signs alone do not fix scale |
| Box constraints: weights in [-1, 1] | Optimal | -7 | Finite, but negative cost weight |
| Simplex: nonnegative weights summing to 1 | Optimal | -3 | Fixed scale and preserved signs |

Seven regression tests cover the descent certificates, solver behavior, and bounded repair. Solver statuses may vary across builds; analytical certificates are the mathematical evidence.

## Reproduce locally

Python 3.9+ and the CBC executable bundled with PuLP are required.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python audit.py
python -m unittest -v
```

No API credentials, GPU, or model downloads are needed. The experiment overwrites generated files under `results/`. Only optimal solutions expose weights; unbounded solver variable values are not presented as solutions.

## The counterexample

Let one judge assign score 3 to every candidate. Set its weight to k > 0 and every other weight to zero. Every candidate then has score S = C - V = -3k.

Select any candidate and set z = Q = -3k. Selected and unselected big-M constraints all hold, even with fixed M = 10000, because every score equals z. Taking k to infinity sends the objective Q to negative infinity without improving any strategy or assignment.

The counterexample establishes that the displayed formulation can be unbounded. Whether this occurs on the paper's training data remains an empirical question.

## Why the repair is bounded

For signed features f = (cost, -entropy, -judge scores), simplex weights make S = w·f a convex combination of finite feature values. Thus S lies in [L, U], the global signed-feature range. The implementation derives M = U - L, sufficient to deactivate every unselected candidate constraint.

This fixes mathematical scale degeneracy, not the quality of the learning objective. Feature units still matter; the optimum may concentrate weight on one judge or set the cost weight to zero. Actual success and cost trade-offs require separate evaluation.

## Solver diagnosis is part of the experiment

On `distinct_scores`, one local CBC run reported `Infeasible` for the free-weight formulation. An explicit ray with cost weight = judge weight = k gives both candidates score -2k, proving feasibility and unboundedness. The logs retain this status for comparison with the analytical result; local executable and temporary paths are redacted. A null weight denotes an unused zero-feature variable, not an estimated value.

## Repository map

- `audit.py`: formulation, repairs, fixtures, report generation.
- `test_audit.py`: mathematical and solver regression tests.
- `results/`: JSON report, LP exports, CBC logs.
- `.github/workflows/tests.yml`: automated tests and experiment artifacts.
- `README.zh-CN.md`: Chinese explanation and project discussion notes.

## References and attribution

- [Paper v3, Appendix D](https://arxiv.org/html/2602.02751v3)
- [Proceedings record](https://proceedings.mlr.press/v306/alazraki26a.html)
- [Authors' dataset repository](https://github.com/facebookresearch/hst-bench)

The experiments use synthetic inputs to isolate the optimization issue. Evaluating the modified weights on HST-Bench is future work. Code and documentation in this repository are MIT licensed; the source paper and dataset retain their original licenses.

# SALE Routing Lab

**A reproducible mathematical audit of weight scaling in strategy-auction routing.**

[中文说明](README.zh-CN.md) · [Experiment report](results/report.json) · [Tests](test_audit.py)

This small research-engineering project independently transcribes the weight optimization displayed in Appendix D.2 of *Scaling Small Agents Through Strategy Auctions* (arXiv v3). It constructs feasible descent rays, compares three constraint modifications, and preserves CBC logs and exported LP models.

**Scope:** synthetic mathematical experiments. This is not the authors' implementation, a reproduction of HST-Bench results, or evidence of improved real-world agent performance.

## Source paper and our contribution

**Scaling Small Agents Through Strategy Auctions** — Lisa Alazraki, William F. Shen, Yoram Bachrach, and Akhil Mathur. **ICML 2026**, PMLR 306:1706–1766. [Published paper](https://proceedings.mlr.press/v306/alazraki26a.html) · [arXiv v3](https://arxiv.org/html/2602.02751v3) · [BibTeX](references.bib).

The original authors introduced **SALE (Strategy Auctions for Workload Efficiency)**. Our audit specifically targets the weight-optimization formulation displayed in **arXiv v3, Appendix D.2**, with D.3–D.4 providing surrounding context. The proceedings link identifies the publication; the versioned arXiv link identifies the formulation audited here.

| Attribution | Content |
|---|---|
| Original paper | SALE framework and the displayed cost–value scoring and weight-optimization formulation |
| This independent project | Synthetic unboundedness counterexamples, constraint comparisons, a simplex boundedness argument, and executable regression tests |

The added constraints are our experimental modifications, not fixes claimed or endorsed by the paper's authors. This repository does not reproduce the full SALE system. When discussing this work, credit the source paper separately from this audit.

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

This disproves a general boundedness guarantee for the displayed formulation. It does **not** establish that the authors' actual training data or implementation has the same solver outcome.

## Why the repair is bounded

For signed features f = (cost, -entropy, -judge scores), simplex weights make S = w·f a convex combination of finite feature values. Thus S lies in [L, U], the global signed-feature range. The implementation derives M = U - L, sufficient to deactivate every unselected candidate constraint.

This fixes mathematical scale degeneracy, not the quality of the learning objective. Feature units still matter; the optimum may concentrate weight on one judge or set the cost weight to zero. Actual success and cost trade-offs require separate evaluation.

## Solver diagnosis is part of the experiment

On `distinct_scores`, one local CBC run reported `Infeasible` for the free-weight formulation. An explicit ray with cost weight = judge weight = k gives both candidates score -2k, proving feasibility and unboundedness. Raw logs and the conflicting status are retained rather than silently rewritten. A null weight denotes an unused zero-feature variable, not an estimated value.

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

As inspected on 2026-12-16, the linked dataset repository exposed data and enrichment scripts; the weight optimizer was not present in its displayed file listing. This audit is independent and unaffiliated. No paper PDFs or benchmark datasets are redistributed. MIT licensing applies only to the original code and documentation in this repository.

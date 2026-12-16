"""Independent audit of SALE v3 Appendix D.2, not author code."""
import json
from pathlib import Path
import pulp

MODES = ('original', 'nonnegative', 'box', 'simplex')

def solve(features, mode, output=None, big_m=10000):
    """features[t][i] = [cost_feature, entropy, judge_1, ...]."""
    if mode not in MODES:
        raise ValueError(mode)
    d = len(features[0][0])
    assert all(len(row) == d for task in features for row in task)
    problem = pulp.LpProblem('sale_' + mode, pulp.LpMinimize)
    low = 0 if mode in ('nonnegative', 'simplex') else (-1 if mode == 'box' else None)
    high = 1 if mode in ('box', 'simplex') else None
    weights = [pulp.LpVariable('w_' + str(j), lowBound=low, upBound=high) for j in range(d)]
    # Explicit None: PuLP defaults must not silently change the paper's domain.
    q = pulp.LpVariable('Q', lowBound=None)
    problem += q
    if mode == 'simplex':
        problem += pulp.lpSum(weights) == 1, 'fix_weight_scale'
        # Every score is a convex combination of signed feature values.
        # Range bounds the score difference between any two candidates.
        signed = [r[0:1] + [-v for v in r[1:]] for t in features for r in t]
        big_m = max(max(r) for r in signed) - min(min(r) for r in signed)
    choices = []
    for t, task in enumerate(features):
        z = pulp.LpVariable('z_' + str(t), lowBound=None)
        xs = [pulp.LpVariable('x_%s_%s' % (t,i), cat='Binary') for i in range(len(task))]
        choices.append(xs)
        problem += pulp.lpSum(xs) == 1
        problem += z <= q
        for i, row in enumerate(task):
            score = weights[0]*row[0] - pulp.lpSum(weights[j]*row[j] for j in range(1,d))
            problem += z >= score - big_m*(1-xs[i])
            problem += z <= score + big_m*(1-xs[i])
    kwargs = {'msg': False, 'timeLimit': 30, 'threads': 1}
    if output:
        output = Path(output); output.mkdir(parents=True, exist_ok=True)
        problem.writeLP(str(output/(mode+'.lp')))
        kwargs['logPath'] = str(output/(mode+'.log'))
    problem.solve(pulp.PULP_CBC_CMD(**kwargs))
    if output:
        log = output / (mode + '.log')
        lines = log.read_text().splitlines()
        log.write_text('\n'.join('command line - [local executable and temporary paths redacted]' if line.startswith('command line - ') else line for line in lines) + '\n')
    status = pulp.LpStatus[problem.status]
    result = {'mode': mode, 'status': status, 'big_m': big_m}
    if status == 'Optimal':
        result.update(objective=pulp.value(q), weights=[pulp.value(w) for w in weights],
                      selected=[max(range(len(xs)), key=lambda i:pulp.value(xs[i])) for xs in choices])
    return result

def ray_check(k, big_m=10000):
    # Four candidates; one judge gives every candidate 3. Set only its weight=k.
    scores = [-3*k]*4
    z = q = -3*k
    xs = [1,0,0,0]
    return all(s-big_m*(1-x) <= z <= s+big_m*(1-x) for s,x in zip(scores,xs)) and z<=q

def main():
    out = Path(__file__).resolve().parent/'results'
    fixtures = {
        'equal_judgments': [[[1,0,3],[2,0,3],[3,0,3],[4,0,3]]],
        'distinct_scores': [[[1,0,3],[2,0,4]]],
    }
    report = {'scope':'Synthetic mathematical audit only; no LLM or HST-Bench reproduction',
              'source':'https://arxiv.org/html/2602.02751v3',
              'pulp_version':pulp.__version__, 'cases':{}}
    for name, data in fixtures.items():
        report['cases'][name]=[solve(data,m,out/name) for m in MODES]
    report['analytical_diagnostics'] = {
        'equal_judgments': 'Unbounded for original and nonnegative: w_j=k, all other weights=0 gives every score -3k.',
        'distinct_scores': 'Unbounded for original and nonnegative: w_c=w_j=k, w_h=0 gives scores k-3k=2k-4k=-2k. All big-M constraints hold. A solver Infeasible status conflicts with this certificate and must not be interpreted as mathematical infeasibility.',
        'unused_weights': 'null means an unused zero-feature weight was eliminated/not assigned by the solver; it is not a learned numerical value.'}
    report['ray_checks']=[{'k':k,'Q':-3*k,'feasible':ray_check(k)} for k in (1,100,10000,10**9)]
    out.mkdir(exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()

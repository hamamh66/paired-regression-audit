"""Extensions of the paired regression audit: mechanism regimes, compatible
loss profiles, audit verdicts against a regression ceiling, and query plans
under unequal query costs. Reads the aggregate CSVs written by audit.py.
H. Hamam, MIT."""
import csv, collections, itertools as it, math, random, statistics as st
from fractions import Fraction as F
from audit import plan, risk

CEILINGS = [F(1, 100), F(2, 100), F(5, 100)]

def load():
    """Group class records by comparison and attach the minimax query sets."""
    comps = collections.OrderedDict()
    for r in csv.DictReader(open('classes.csv')):
        key = (r['dataset'], int(r['seed']), r['old'], r['new'])
        comps.setdefault(key, dict(n=[], l=[], w=[], x=[], queries={}))
        c = comps[key]
        c['n'].append(int(r['n'])); c['l'].append(int(r['lower']))
        c['w'].append(int(r['upper']) - int(r['lower']))
        c['x'].append(int(r['loss']) - int(r['lower']))
    for r in csv.DictReader(open('budgets.csv')):
        key = (r['dataset'], int(r['seed']), r['old'], r['new'])
        comps[key]['queries'][int(r['k'])] = [int(v) for v in r['queries'].split()]
    return comps

# ------------------------------------------------------- one-sort planner
def curve(n, w, h):
    """Algorithm 1: optimum D(k) and a query set for every budget from one sort."""
    C = len(n)
    order = sorted(range(C), key=lambda i: (F(min(w[i], h), n[i]), i))
    q = [F(min(w[i], h), n[i]) for i in order]
    prefix = [0]
    for i in order: prefix.append(prefix[-1] + w[i])
    suffix = [None] * (C + 1)                               # largest size from position m-1 on
    for pos in range(C - 1, -1, -1):
        best = suffix[pos + 1]
        suffix[pos] = order[pos] if best is None or n[order[pos]] >= n[best] else best
    out = []
    for k in range(C):
        m = C - k; j = suffix[m - 1]
        second = max(q[m - 2] if m > 1 else F(0), F(prefix[m - 1], n[j]))
        keep = order[:m] if q[m - 1] <= second else order[:m - 1] + [j]
        out.append((min(q[m - 1], second), sorted(set(range(C)) - set(keep))))
    return out

def exact_risk(n, w, h, keep):
    V = sum(w[i] for i in keep)
    return max((F(min(w[i], V - w[i], h), n[i]) for i in keep), default=F(0))

def check_curve(comps, trials=20000, seed=2):
    done = 0
    def one(n, w, h):
        C = len(n)
        for k, (value, query) in enumerate(curve(n, w, h)):
            keep = [i for i in range(C) if i not in query]
            ref = [i for i in range(C) if i not in plan(n, w, h, k)]
            assert len(query) == k and exact_risk(n, w, h, keep) == value == exact_risk(n, w, h, ref)
    for c in comps.values():
        s = sum(c['x']); one(c['n'], c['w'], min(s, sum(c['w']) - s)); done += len(c['n'])
    rng = random.Random(seed)
    for _ in range(trials):
        C = rng.randint(1, 8)
        n = [rng.randint(2, 60) for _ in range(C)]
        w = [rng.randint(0, v // 2) for v in n]
        s = rng.randint(0, sum(w)); one(n, w, min(s, sum(w) - s))
    return done, trials

# ---------------------------------------------------------------- profiles
def profiles(w, s=None):
    """Number of integer loss vectors with 0<=x_i<=w_i (and sum s if given)."""
    if s is None:
        return math.prod(v + 1 for v in w)
    poly = [1]
    for v in w:
        new = [0] * (len(poly) + v)
        run = 0
        for j in range(len(new)):          # sliding window of length v+1
            if j < len(poly): run += poly[j]
            if j - v - 1 >= 0: run -= poly[j - v - 1]
            new[j] = run
        poly = new
    return poly[s] if 0 <= s < len(poly) else 0

# ---------------------------------------------------------------- verdicts
def interval(c, queried, i):
    """Excess-loss interval of class i after the queried counts are revealed."""
    if i in queried: return c['x'][i], c['x'][i]
    keep = [j for j in range(len(c['n'])) if j not in queried]
    V = sum(c['w'][j] for j in keep); z = sum(c['x'][j] for j in keep)
    return max(0, z - V + c['w'][i]), min(c['w'][i], z)

def unresolved(c, queried, tau, marginal=False):
    """Classes whose compliance with ceiling tau is neither proved nor refuted."""
    out = []
    keep = [j for j in range(len(c['n'])) if j not in queried]
    V = sum(c['w'][j] for j in keep); z = sum(c['x'][j] for j in keep)
    for i in range(len(c['n'])):
        cap = (tau * c['n'][i]).__floor__() - c['l'][i]     # admissible excess
        lo, hi = (0, c['w'][i]) if marginal else interval(c, queried, i)
        open_ = lo <= cap < hi
        if not marginal and i not in queried:               # Proposition 3
            assert open_ == (0 <= cap < c['w'][i] and cap < z <= cap + V - c['w'][i])
        if open_: out.append(i)
    return out

def oracle(c, tau):
    """Fewest revealed counts that settle every verdict, knowing the answers."""
    C = len(c['n'])
    for k in range(C):
        for q in it.combinations(range(C), k):
            if not unresolved(c, set(q), tau): return k
    return C - 1

def settle(c, tau, choose):
    """Query unresolved classes one at a time until every verdict is settled."""
    queried = set()
    while True:
        open_ = unresolved(c, queried, tau)
        if not open_: return len(queried)
        queried.add(choose(c, open_))

def largest_capacity(c, open_):
    return max(open_, key=lambda i: (c['w'][i], -i))

# ------------------------------------------------------------ unequal costs
def cheapest(n, w, h, cost, t):
    """Minimum total query cost guaranteeing worst-case width <= t.
    Ordinary classes are kept for free; one exceptional class may be kept
    with a subset of ordinary classes chosen by a 0-1 knapsack."""
    C = len(n)
    E = [i for i in range(C) if F(min(w[i], h), n[i]) <= t]
    out = [j for j in range(C) if j not in E]
    base = sum(cost[j] for j in out)                        # query every non-ordinary class
    if not out: return base
    B = max((t * n[j]).__floor__() for j in out)
    best = [0] * (B + 1)                                    # best[c]: max kept cost within capacity c
    for i in E:
        if w[i] == 0:
            best = [v + cost[i] for v in best]
        else:
            for c_ in range(B, w[i] - 1, -1):
                best[c_] = max(best[c_], best[c_ - w[i]] + cost[i])
    allE = sum(cost[i] for i in E)
    alt = min(base - cost[j] + allE - best[(t * n[j]).__floor__()] for j in out)
    return min(base, alt)

def cheapest_brute(n, w, h, cost, t):
    C = len(n); best = None
    for m in range(C + 1):
        for keep in it.combinations(range(C), m):
            V = sum(w[i] for i in keep)                     # exact rational form of (3)
            if all(F(min(w[i], V - w[i], h), n[i]) <= t for i in keep):
                v = sum(cost[i] for i in range(C) if i not in keep)
                best = v if best is None else min(best, v)
    return best

def check_costs(trials=20000, seed=0):
    rng = random.Random(seed)
    for _ in range(trials):
        C = rng.randint(1, 7)
        n = [rng.randint(4, 40) for _ in range(C)]
        w = [rng.randint(0, v // 2) for v in n]
        s = rng.randint(0, sum(w)); h = min(s, sum(w) - s)
        cost = [rng.randint(1, 9) for _ in range(C)]
        t = F(rng.randint(0, 12), rng.choice([20, 37, 50, 100]))
        assert cheapest(n, w, h, cost, t) == cheapest_brute(n, w, h, cost, t)
        unit = cheapest(n, w, h, [1] * C, t)                # unit costs recover Theorem 2
        assert unit == cheapest_brute(n, w, h, [1] * C, t)
    return trials

def knapsack_instance(weights, values, B):
    """Embed a 0-1 knapsack instance in the audit problem (hardness argument)."""
    N = 2 * (B + 1) * max(1, B)
    n = [N * v for v in weights] + [N]
    w = list(weights) + [B + 1]
    h = min(B + 1, sum(weights))
    cost = list(values) + [1 + sum(values)]
    return n, w, h, cost, F(B, N)

def check_knapsack(trials=3000, seed=1):
    rng = random.Random(seed); done = 0
    while done < trials:
        p = rng.randint(1, 7)
        wt = [rng.randint(1, 9) for _ in range(p)]; val = [rng.randint(1, 9) for _ in range(p)]
        if sum(wt) < 2: continue
        done += 1
        B = rng.randint(1, sum(wt) - 1)
        opt = max(sum(val[i] for i in S) for m in range(p + 1) for S in it.combinations(range(p), m)
                  if sum(wt[i] for i in S) <= B)
        n, w, h, cost, t = knapsack_instance(wt, val, B)
        assert cheapest(n, w, h, cost, t) == sum(val) - opt == cheapest_brute(n, w, h, cost, t)
    return trials

# ------------------------------------------------------------------- report
def run():
    comps = load(); lines = []
    say = lambda *a: lines.append(' '.join(str(v) for v in a))
    names = ['Iris', 'Wine', 'WDBC', 'Digits']
    # 1. Regime of each comparison once the total is supplied.
    regimes = []
    for key, c in comps.items():
        n, w, x = c['n'], c['w'], c['x']; W = sum(w); s = sum(x); h = min(s, W - s)
        J = range(len(n))
        marg = max(F(w[i], n[i]) for i in J); tot = max(F(min(w[i], W - w[i], h), n[i]) for i in J)
        reg = 'identified' if tot == 0 else ('tightened' if tot < marg else 'unchanged')
        regimes.append(dict(dataset=key[0], seed=key[1], old=key[2], new=key[3], W=W, s=s, h=h,
                            regime=reg, bits_margins=math.log2(profiles(w)), bits_total=math.log2(profiles(w, s))))
    say('regime identified tightened unchanged | median bits margins, total')
    for d in names:
        r = [v for v in regimes if v['dataset'] == d]
        say(d, *[sum(v['regime'] == g for v in r) for g in ['identified', 'tightened', 'unchanged']], '|',
            round(st.median(v['bits_margins'] for v in r), 2), round(st.median(v['bits_total'] for v in r), 2))
    # 2. Compatible profiles in the opening example and along the Digits budget curve.
    c = comps[('Digits', 6, 'centroid', 'gnb')]
    say('example profiles margins', profiles(c['w']), 'with total', profiles(c['w'], sum(c['x'])))
    for k in range(10):
        q = c['queries'][k]; keep = [i for i in range(10) if i not in q]
        say('example k', k, 'queries', q, 'profiles', profiles([c['w'][i] for i in keep], sum(c['x'][i] for i in keep)))
    bits = []
    for k in range(10):
        vals = []
        for key, c in comps.items():
            if key[0] != 'Digits': continue
            keep = [i for i in range(10) if i not in c['queries'][k]]
            vals.append(math.log2(profiles([c['w'][i] for i in keep], sum(c['x'][i] for i in keep))))
        bits.append(st.mean(vals)); say('Digits mean bits k', k, round(bits[-1], 2))
    say('Digits mean bits margins only', round(st.mean(v['bits_margins'] for v in regimes if v['dataset'] == 'Digits'), 2))
    # 3. Verdicts against a regression ceiling.
    rows = []
    for key, c in comps.items():
        C = len(c['n'])
        for tau in CEILINGS:
            base = dict(dataset=key[0], seed=key[1], old=key[2], new=key[3], ceiling=float(tau), classes=C,
                        breaches=sum(c['l'][i] + c['x'][i] > tau * c['n'][i] for i in range(C)),
                        oracle=oracle(c, tau))
            rows.append(dict(**base, info='margins', unresolved=len(unresolved(c, set(), tau, True)), uniform=''))
            for k in range(C):
                allq = [len(unresolved(c, set(q), tau)) for q in it.combinations(range(C), k)]
                rows.append(dict(**base, info=k, unresolved=len(unresolved(c, set(c['queries'][k]), tau)),
                                 uniform=sum(allq) / len(allq)))
    with open('verdicts.csv', 'w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0])); out.writeheader(); out.writerows(rows)
    with open('regimes.csv', 'w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(regimes[0])); out.writeheader(); out.writerows(regimes)
    for tau in CEILINGS:
        for d in names:
            r = [v for v in rows if v['dataset'] == d and v['ceiling'] == float(tau)]
            tot = sum(v['classes'] for v in r if v['info'] == 'margins')
            stats = []
            for info in ['margins'] + list(range(10)):
                z = [v for v in r if v['info'] == info]
                if z: stats.append('%s:%d/%d' % (info, sum(v['unresolved'] for v in z), sum(v['unresolved'] == 0 for v in z)))
            z = [v for v in r if v['info'] == 'margins']
            say('verdict', float(tau), d, 'classes', tot, 'breaches', sum(v['breaches'] for v in z),
                'oracle mean', round(st.mean(v['oracle'] for v in z), 3), 'unresolved/settled-comparisons', *stats)
        z = [v for v in rows if v['dataset'] == 'Digits' and v['ceiling'] == float(tau) and v['info'] != 'margins']
        say('verdict', float(tau), 'Digits uniform unresolved', *[round(sum(v['uniform'] for v in z if v['info'] == k), 1) for k in range(10)])
    rng = random.Random(0)
    for tau in CEILINGS:
        for d in names:
            cs = [c for key, c in comps.items() if key[0] == d]
            exact = sum(next(k for k in range(len(c['n'])) if risk(c['n'], c['w'], min(sum(c['x']), sum(c['w']) - sum(c['x'])),
                        [i for i in range(len(c['n'])) if i not in c['queries'][k]]) == 0) for c in cs)
            directed = sum(settle(c, tau, largest_capacity) for c in cs)
            rand = st.mean(sum(settle(c, tau, lambda c, o: rng.choice(o)) for c in cs) for _ in range(20))
            say('settle', float(tau), d, 'exact-guarantee', exact, 'largest-capacity', directed,
                'random-unresolved', round(rand, 1), 'oracle', sum(oracle(c, tau) for c in cs))
    say('one-sort planner agrees with the reference planner on (benchmark budgets, random instances)', *check_curve(comps))
    # 4. Unequal query costs.
    say('cost planner agrees with exhaustive search on', check_costs(), 'random instances')
    say('knapsack embedding verified on', check_knapsack(), 'random instances')
    open('extensions_summary.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))

if __name__ == '__main__': run()

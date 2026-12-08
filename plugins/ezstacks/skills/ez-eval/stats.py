#!/usr/bin/env python3
"""Score eval trials (stdlib only).

  python3 stats.py results.jsonl [--k 5]
  python3 stats.py selftest

results.jsonl has one trial per line: {"task": "t1", "trial": 1, "pass": true}
"pass" may also be null for an unknown verdict; unknowns are counted, not scored.
"""
import json
import math
import sys
from collections import OrderedDict


def wilson(passes, n, z=1.96):
    """95% Wilson interval for a pass rate. Stays inside [0, 1] for small n."""
    if n == 0:
        return (0.0, 0.0)
    p = passes / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, mid - half), min(1.0, mid + half))


def pass_at_k(n, c, k):
    """Chance at least one of k trials passes, from c passes in n (unbiased estimator)."""
    if k > n:
        return None
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def pass_hat_k(n, c, k):
    """Chance all k trials pass, from c passes in n (without replacement)."""
    if k > n:
        return None
    return math.comb(c, k) / math.comb(n, k)


def load(path):
    tasks = OrderedDict()
    with open(path) as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if "task" not in row or "pass" not in row:
                raise ValueError(f"line {i}: needs task and pass")
            if row["pass"] not in (True, False, None):
                raise ValueError(f"line {i}: pass must be true, false or null")
            tasks.setdefault(str(row["task"]), []).append(row["pass"])
    return tasks


def score(tasks, k):
    rows, tp, tn, unknown = [], 0, 0, 0
    at, hat = [], []
    for name, trials in tasks.items():
        graded = [t for t in trials if t is not None]
        n, c = len(graded), sum(graded)
        unknown += len(trials) - n
        tp, tn = tp + c, tn + n
        a, h = pass_at_k(n, c, k), pass_hat_k(n, c, k)
        if a is not None:
            at.append(a)
            hat.append(h)
        rows.append((name, n, c, a, h))
    return {
        "rows": rows,
        "passes": tp,
        "graded": tn,
        "unknown": unknown,
        "rate": tp / tn if tn else 0.0,
        "ci": wilson(tp, tn),
        "pass_at_k": sum(at) / len(at) if at else None,
        "pass_hat_k": sum(hat) / len(hat) if hat else None,
        "short": len(rows) - len(at),
    }


def fmt(x):
    return "  -  " if x is None else f"{x:.2f}"


def report(s, k):
    out = [f"{'task':<24} {'n':>3} {'pass':>4}  pass@{k}  pass^{k}"]
    for name, n, c, a, h in s["rows"]:
        out.append(f"{name[:24]:<24} {n:>3} {c:>4}   {fmt(a)}   {fmt(h)}")
    lo, hi = s["ci"]
    out.append("")
    out.append(f"pass rate  {s['rate']:.2f}  [{lo:.2f}, {hi:.2f}]  ({s['passes']}/{s['graded']} trials)")
    out.append(f"pass@{k}     {fmt(s['pass_at_k'])}")
    out.append(f"pass^{k}     {fmt(s['pass_hat_k'])}")
    if s["unknown"]:
        out.append(f"unknown    {s['unknown']} trials (not scored; check the grader)")
    if s["short"]:
        out.append(f"skipped    {s['short']} tasks with fewer than {k} graded trials in pass@{k}/pass^{k}")
    zero = [r[0] for r in s["rows"] if r[1] and r[2] == 0]
    if zero:
        out.append(f"0% tasks   {', '.join(zero)} (read these: often a broken task, not a weak agent)")
    return "\n".join(out)


def selftest():
    assert abs(pass_hat_k(4, 3, 3) - 0.25) < 1e-9  # C(3,3)/C(4,3)
    assert pass_at_k(5, 0, 3) == 0.0
    assert pass_at_k(5, 3, 3) == 1.0  # only 2 failures, can't draw 3
    assert abs(pass_at_k(4, 1, 2) - 0.5) < 1e-9  # 1 - C(3,2)/C(4,2)
    assert pass_hat_k(2, 2, 3) is None
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and 0.25 < hi < 0.35
    lo, hi = wilson(75, 100)
    assert 0.65 < lo < 0.75 < hi < 0.83
    s = score(OrderedDict([("a", [True] * 5), ("b", [True, True, False, None, True])]), 3)
    assert s["graded"] == 9 and s["passes"] == 8 and s["unknown"] == 1
    assert abs(s["pass_hat_k"] - (1.0 + 0.25) / 2) < 1e-9
    print("ok: stats selftest")


def main(argv):
    if argv[:1] == ["selftest"]:
        selftest()
        return 0
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    k = 5
    if "--k" in argv:
        i = argv.index("--k")
        k = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if k < 1:
        print("k must be at least 1", file=sys.stderr)
        return 2
    s = score(load(argv[0]), k)
    print(report(s, k))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

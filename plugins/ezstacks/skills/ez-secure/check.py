#!/usr/bin/env python3
"""Validate ez-secure audit files (stdlib only).

  python3 check.py ledger   coverage-ledger.json
  python3 check.py findings findings.json [coverage-ledger.json]
  python3 check.py selftest
"""
import json
import re
import sys

STATUS = {"pending", "covered", "deferred", "out_of_scope"}
VERDICT = {"confirmed", "needs_validation", "rejected"}
SEVERITY = {"critical", "high", "medium", "low"}
LOCATION = re.compile(r".+:\d+(-\d+)?$")


def _text(x):
    return isinstance(x, str) and x.strip() != ""


def _list(x):
    return isinstance(x, list) and len(x) > 0


def _ids(items, label, errs):
    seen = set()
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            errs.append(f"{label}[{i}]: not an object")
            continue
        k = it.get("id")
        if not _text(k):
            errs.append(f"{label}[{i}]: missing id")
        elif k in seen:
            errs.append(f"{label}[{i}]: duplicate id {k}")
        seen.add(k)
    return seen


def check_ledger(doc):
    errs = []
    units = doc.get("units") if isinstance(doc, dict) else None
    if not _list(units):
        return ["units: must be a non-empty list"]
    _ids(units, "units", errs)
    for u in (u for u in units if isinstance(u, dict)):
        uid = u.get("id", "?")
        for f in ("surface", "boundary"):
            if not _text(u.get(f)):
                errs.append(f"{uid}: missing {f}")
        for f in ("paths", "classes"):
            if not _list(u.get(f)):
                errs.append(f"{uid}: {f} must be a non-empty list")
        st = u.get("status")
        if st not in STATUS:
            errs.append(f"{uid}: status must be one of {sorted(STATUS)}")
        if st == "covered" and not _text(u.get("evidence")):
            errs.append(f"{uid}: covered needs evidence")
        if st in ("deferred", "out_of_scope") and not _text(u.get("reason")):
            errs.append(f"{uid}: {st} needs reason")
    return errs


def check_findings(doc, ledger=None):
    errs = []
    recs = doc.get("findings") if isinstance(doc, dict) else None
    if not isinstance(recs, list):
        return ["findings: must be a list"]
    _ids(recs, "findings", errs)
    units = {u.get("id") for u in ledger.get("units", []) if isinstance(u, dict)} if ledger else None
    for r in (r for r in recs if isinstance(r, dict)):
        rid = r.get("id", "?")
        for f in ("title", "unit", "class", "verifier"):
            if not _text(r.get(f)):
                errs.append(f"{rid}: missing {f}")
        if not (_text(r.get("location")) and LOCATION.match(r["location"])):
            errs.append(f"{rid}: location must be path:line")
        if units is not None and r.get("unit") not in units:
            errs.append(f"{rid}: unit {r.get('unit')} not in ledger")
        v = r.get("verdict")
        if v not in VERDICT:
            errs.append(f"{rid}: verdict must be one of {sorted(VERDICT)}")
        elif v == "confirmed":
            if not _list(r.get("trace")):
                errs.append(f"{rid}: confirmed needs a non-empty trace")
            if r.get("severity") not in SEVERITY:
                errs.append(f"{rid}: confirmed needs severity in {sorted(SEVERITY)}")
            for f in ("impact", "reproduction", "fix"):
                if not _text(r.get(f)):
                    errs.append(f"{rid}: confirmed needs {f}")
        else:
            if "severity" in r:
                errs.append(f"{rid}: {v} must not have severity")
            need = "missing_fact" if v == "needs_validation" else "disproof"
            if not _text(r.get(need)):
                errs.append(f"{rid}: {v} needs {need}")
    return errs


def selftest():
    unit = {"id": "U1", "surface": "POST /x", "boundary": "net -> app", "paths": ["a.py"],
            "classes": ["injection"], "status": "covered", "evidence": "bound params a.py:3"}
    ledger = {"units": [unit]}
    assert check_ledger(ledger) == []
    assert check_ledger({"units": []})
    assert check_ledger({"units": [dict(unit, status="covered", evidence="")]})
    assert check_ledger({"units": [dict(unit, status="deferred")]})
    assert check_ledger({"units": [unit, unit]})  # duplicate id
    base = {"id": "F1", "title": "t", "unit": "U1", "class": "authz", "location": "a.py:9", "verifier": "v#1"}
    ok = dict(base, verdict="confirmed", trace=["a.py:9"], severity="high", impact="i", reproduction="r", fix="f")
    assert check_findings({"findings": [ok]}, ledger) == []
    assert check_findings({"findings": [dict(ok, severity="severe")]})
    assert check_findings({"findings": [dict(ok, unit="U9")]}, ledger)
    assert check_findings({"findings": [dict(ok, location="a.py")]})
    nv = dict(base, verdict="needs_validation", missing_fact="reachable?")
    assert check_findings({"findings": [nv]}) == []
    assert check_findings({"findings": [dict(nv, severity="low")]})  # no severity allowed
    rj = dict(base, verdict="rejected", disproof="bound at a.py:3")
    assert check_findings({"findings": [rj]}) == []
    assert check_findings({"findings": [dict(rj, disproof="")]})
    print("ok: selftest passed")


def main(argv):
    if argv[1:2] == ["selftest"]:
        return selftest()
    if len(argv) < 3 or argv[1] not in ("ledger", "findings"):
        sys.exit(__doc__)
    load = lambda p: json.load(open(p, encoding="utf-8"))
    try:
        doc = load(argv[2])
        errs = check_ledger(doc) if argv[1] == "ledger" else check_findings(doc, load(argv[3]) if len(argv) > 3 else None)
    except (OSError, json.JSONDecodeError) as e:
        errs = [f"cannot read: {e}"]
    for e in errs:
        print("ERROR", e)
    print("ok" if not errs else f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main(sys.argv)

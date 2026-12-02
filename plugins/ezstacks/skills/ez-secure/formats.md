# Formats

`check.py` enforces everything marked **must**.

## coverage-ledger.json

```json
{
  "target": "my-app",
  "commit": "3f2a9c1",
  "run": 2,
  "profile": "standard",
  "units": [
    {
      "id": "U1",
      "surface": "POST /api/upload",
      "boundary": "internet -> app server",
      "paths": ["src/routes/upload.ts", "src/lib/storage.ts"],
      "classes": ["injection", "path-traversal", "resource-exhaustion"],
      "status": "covered",
      "evidence": "filename normalized at storage.ts:41; size capped at upload.ts:12; checked SSRF via url param: none"
    },
    {
      "id": "U2",
      "surface": "admin CLI",
      "boundary": "local operator -> db",
      "paths": ["cli/admin.ts"],
      "classes": ["authz"],
      "status": "out_of_scope",
      "reason": "operator-only tool, same trust as the db owner"
    }
  ]
}
```

- `units` **must** be a non-empty list, and every `id` **must** be unique.
- `status` **must** be `pending`, `covered`, `deferred`, or `out_of_scope`.
- `paths` and `classes` **must** be non-empty lists.
- `covered` **must** have `evidence`. `deferred` and `out_of_scope` **must** have `reason`.

## findings.json

```json
{
  "target": "my-app",
  "commit": "3f2a9c1",
  "run": 2,
  "findings": [
    {
      "id": "F1",
      "title": "Tenant id taken from request body on invoice export",
      "verdict": "confirmed",
      "unit": "U1",
      "class": "authz",
      "location": "src/routes/export.ts:58",
      "trace": ["body.tenantId read at export.ts:52", "passed to queryInvoices at export.ts:58", "no ownership check in invoices.ts:20-44"],
      "severity": "high",
      "impact": "any signed-in user can export another tenant's invoices",
      "reproduction": "sandbox: two seeded tenants; user A requests tenantId=B; 200 with B's rows",
      "fix": "derive tenantId from the session at export.ts:52",
      "verifier": "ez-verifier#7"
    },
    {
      "id": "F2",
      "title": "Webhook signature may be skipped on retry path",
      "verdict": "needs_validation",
      "unit": "U1",
      "class": "protocols",
      "location": "src/hooks/stripe.ts:90",
      "trace": ["retry handler at stripe.ts:88 calls process() directly"],
      "missing_fact": "whether the retry route is reachable from outside the worker network",
      "verifier": "ez-verifier#9"
    },
    {
      "id": "F3",
      "title": "SQL injection in search",
      "verdict": "rejected",
      "unit": "U1",
      "class": "injection",
      "location": "src/db/search.ts:17",
      "disproof": "query uses parameter binding at search.ts:17; the string concat is the column whitelist at :12",
      "verifier": "ez-verifier#4"
    }
  ]
}
```

- Every record **must** have a unique `id`, plus `title`, `verdict`, `unit`, `class`, `location` (`path:line`), and `verifier`.
- `verdict` **must** be `confirmed`, `needs_validation`, or `rejected`.
- `confirmed` **must** have `trace` (non-empty), `severity` (`critical`, `high`, `medium`, or `low`), `impact`, `reproduction`, and `fix`.
- `needs_validation` **must** have `missing_fact` and **must not** have `severity`.
- `rejected` **must** have `disproof` and **must not** have `severity`.
- When the ledger is passed to the validator, `unit` **must** name a ledger unit.

## Severity

| | Contained impact | Data or account exposure | Full compromise |
|---|---|---|---|
| **Unauthenticated, reliable** | medium | high | critical |
| **Needs an account or a condition** | low | medium | high |
| **Needs privileged access or an unlikely condition** | low | low | medium |

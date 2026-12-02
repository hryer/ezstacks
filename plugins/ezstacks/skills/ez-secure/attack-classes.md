# Attack classes

Recon decides which sections apply, and hunters get only those. Every question means: trace untrusted input from where it enters to where it's used, and find the control that stops it, or show there is none.

## core (always)

- **injection**: Does untrusted input reach SQL/NoSQL queries, shell commands, `eval`, templates, LDAP, XPath, or log formats without binding or escaping?
- **authn**: Can a route that should require login be reached without it? Can a reset, invite or magic link be replayed, guessed, or used past expiry?
- **authz**: Is ownership checked on every object access (IDOR), or is the id trusted from the request? Can a role escalate through a mass-assignment field?
- **secrets**: Are keys in source, history, logs, error pages, client bundles, or CI output?
- **crypto**: Is there custom crypto, ECB, a static IV, MD5/SHA1 for passwords, `==` on tokens, or a non-crypto RNG for tokens?
- **ssrf**: Can a user-supplied URL make the server fetch internal hosts or the cloud metadata service (169.254.169.254)? Are redirects followed?
- **path-traversal**: Do user-controlled names reach filesystem paths, archive extraction (zip-slip), or `send_file`?
- **deserialization**: Is untrusted data passed to pickle, Java serialization, YAML full load, or object-mapping with type hints?
- **race**: Is there check-then-act on balances, quotas, coupons, or files (TOCTOU)? Missing locks or transactions on money?

## web-auth

Session fixation, cookie flags (`HttpOnly`, `Secure`, `SameSite`), JWT `alg:none` or key confusion, unverified `kid`/`jku`, OAuth `redirect_uri` and `state` checks, PKCE, CSRF on state-changing routes, CORS reflecting origins with credentials, open redirects, cache keys missing auth (web cache poisoning or deception), request smuggling between proxy and app, host-header trust.

## client-side

DOM XSS (`innerHTML`, `dangerouslySetInnerHTML`, `v-html`, markdown renderers), `postMessage` without origin checks, prototype pollution through merge or deep-set, clickjacking on sensitive actions, tokens in `localStorage`, third-party scripts with page access.

## ai-llm

Direct and indirect prompt injection (from fetched pages, files, emails, tool results), tools with more power than the task needs, model output passed to shells, SQL, HTML or URLs, data exfiltration through rendered links or images, missing human confirmation on irreversible tool actions, system prompts or secrets reachable by the model.

## supply-chain

Dependency confusion (internal names on public registries), typosquats, `postinstall` scripts, unpinned versions or GitHub Actions (`@main`), `pull_request_target` with checkout of PR code, CI secrets exposed to forks, unsigned releases, self-update without signature checks, plugin or extension loading from writable paths.

## cloud-deploy

IAM wildcards (`*:*`), public buckets, IaC defaults (open security groups, unencrypted stores), containers as root or privileged, mounted Docker socket, exposed admin or debug endpoints, metadata service reachable from workloads, secrets in env files committed or baked into images.

## data-isolation

Tenant id checked on read but not on write/list/search/export; cache keys missing tenant or user; search indexes shared across tenants; exports and backups readable by the wrong party; soft-deleted data still served; restore or migration crossing tenants.

## resource-exhaustion

Unbounded body, upload, array, page size, or recursion; ReDoS-prone regexes on input; decompression bombs; fan-out amplification (one request triggering N jobs); missing rate limits on expensive or paid operations (LLM calls, SMS, email) that let an attacker run up spend.

## memory-safety

`unsafe` blocks, raw pointers, unchecked indexing or `memcpy` lengths, integer overflow before allocation, use-after-free, double free, format strings, FFI boundaries trusting foreign lengths, parsers of binary formats.

## protocols

Webhook signatures not verified or verified after parsing, replay without timestamp or nonce, gRPC or RPC methods missing authz interceptors, message queues accepting unauthenticated producers, poison messages crashing consumers, unauthenticated GraphQL introspection, or query depth with no limit.

## local-ipc

Deep links or custom URL schemes triggering actions, webviews with JS bridges loading remote content, exported Android components, local HTTP or socket servers without auth, world-writable files or sockets, helper binaries running with elevated privilege on caller-supplied paths.

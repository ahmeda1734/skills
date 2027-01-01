# Looking from outside

From ECC `web-perimeter-owasp-2025-audit` (229a81a, MIT, `../LICENSE-ECC.txt`), shortened. Their optional outside scanner,
an outside package, is left out: it would tell a third party which site is checked.

Only the person's own site, or with its owner's permission. Reading requests with `curl --connect-timeout 3 --max-time 5`.
A secret that shows up is reported as «it is there», never printed.

| Ask for | Bad when |
|---|---|
| `/.git/HEAD`, `/.git/config` | 200 with `ref:` or `[core]` (a 403 on the folder alone proves nothing) |
| `/.env`, `/docker-compose.yml` | 200 with their content, not the site's own not-found page |
| `/package.json`, lock files, `/.npmrc`, `/.yarnrc.yml` | 200: your parts list, sometimes a token |
| the scripts' `.js.map` | your source code is public |
| `http://…` | no 301 or 308 to `https://` |
| a page that does not exist, a bad request to the API | a stack trace, file paths, library or database names |
| with `Origin: https://probe.invalid` | it is echoed in `Access-Control-Allow-Origin` **with** credentials allowed |

Headers to see: `Strict-Transport-Security` (add `includeSubDomains` only when every subdomain has HTTPS; `preload` takes
months to undo), `Content-Security-Policy` with `default-src`, `object-src 'none'`, `base-uri`, `frame-ancestors`
(flag `unsafe-eval`, and `unsafe-inline` without a nonce or hash), `X-Content-Type-Options: nosniff`, `Referrer-Policy`.
Login cookies: `HttpOnly`, `Secure`, a `SameSite`. Scripts from another server: `integrity` and `crossorigin`.
Nice to have: `/.well-known/security.txt` with `Contact:` and a future `Expires:`. Rules for AI crawlers in `robots.txt`
are a request, not a wall.

## With a cache in front (CDN): can a header poison it?

Only on a throwaway key, so no real visitor can be served the result. First prove the query string is part of the key:
two requests with `?cb=A` end in `HIT`, then `?cb=B` must be a `MISS`; if not, stop and test on a staging copy. Then, with
a fresh random key, one request with `X-Forwarded-Host: probe.invalid`, and one without it to the same address. The word
appearing in the first answer is a reflection to fix; appearing in the second, from cache, is poisoning: every visitor
could be sent to another server.

## Closing the paths

A header list in `next.config` cannot block a path. Block dot files (except `/.well-known/`), package and lock files in
the host, the CDN, or Next.js `proxy.ts` (`middleware.ts` before 16). Then ask for each again and see the 404.

## Say what this cannot see

Who may read whose data, logins and sessions, injections, race conditions, logging. Those need the code
([code](code.md)) or tests with two real accounts.

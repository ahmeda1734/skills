# Writing or reviewing the code

From ECC `security-review` (229a81a, MIT, `../LICENSE-ECC.txt`), shortened; its blockchain part left out.

## Keys and secrets

- Only in the environment or the host's secret store, never in code. `.env*` in `.gitignore`. Stop at start when one is
  missing or empty.
- Anything named `NEXT_PUBLIC_...` or `VITE_...` is shipped to every browser: no secret under such a name. In Supabase the
  publishable key (`sb_publishable_...`) is meant to be public (safe only with row rules); the secret key (`sb_secret_...`)
  skips every rule and never leaves the server. The old `anon` and `service_role` keys are being retired: move off them.
- One that reached git history, a log or the page: change it at its provider. Rewriting history does not revoke it.

## What comes in

- Check every input on the server against a schema (zod or the like): types, lengths, ranges, allowed values.
- SQL with parameters only, the driver's placeholders; never strings glued together.
- No raw HTML from users. If formatting is needed, clean it with DOMPurify and a short list of allowed tags.
- Errors: a plain sentence to the person, the detail in the server's log. Logs hold no passwords, tokens or card numbers.

## Who may do what

- Session in a `HttpOnly; Secure; SameSite=Lax; Path=/` cookie, not in `localStorage` (any injected script reads that).
- Every request that reads or changes something asks on the server: who is this, and may they touch **this** row. An
  id in the address is the easiest thing in the world to change.

Row level security (Postgres, Supabase), tried here:

```sql
alter table profiles enable row level security;          -- without this, grants alone decide
create policy own_row on profiles for update using (id = auth.uid());
-- the policy picks rows, not columns: the user above could set their own role
revoke update on table profiles from public, anon, authenticated;
grant update (display_name, avatar_url) on table profiles to authenticated;
-- the same care for insert: rows are created on a trusted server path
revoke insert on table profiles from public, anon, authenticated;
-- a view reads with its owner's rights and walks past the policy, unless told otherwise
create view people with (security_invoker = true) as select id, display_name from profiles;
```

Roles are safest in a table of their own, row security on and no policy for ordinary users.

## Requests from other pages (CSRF)

Nothing changes on `GET`. For cookie logins, one of: a token bound to the session (synchronizer or signed double
submit), or the `Sec-Fetch-Site` header: accept `same-origin` and `none`; `same-site` only if **every** sibling subdomain
is trusted (rejecting only `cross-site` lets them through); without the header fall back to `Origin` or `Referer`, and
refuse a request that has none of them. A door that must accept other sites (embed, sign-in between sites) needs the token.

## Uploads

Name and `type` are chosen by the sender. On the server, tried here:

```ts
import { fileTypeFromBuffer } from 'file-type'
import sharp from 'sharp'

async function cleanImage(buf: Buffer) {
  if (buf.length > 5 * 1024 * 1024) throw new Error('too large')
  const kind = await fileTypeFromBuffer(buf)                // from the bytes: only a first filter
  if (!kind || !['image/jpeg', 'image/png', 'image/gif'].includes(kind.mime)) throw new Error('not an image we take')
  const data = await sharp(buf, { limitInputPixels: 4096 * 4096, animated: true })  // tiny file, huge picture: refused
    .autoOrient()                                           // before the EXIF tag is dropped
    .toFormat(kind.ext === 'png' ? 'png' : kind.ext === 'gif' ? 'gif' : 'jpeg')
    .toBuffer()                                             // decoding fails on fakes; extra bytes and metadata go
  return { ext: kind.ext, data }                            // store this, under a name the server makes
}
```

Limit the body size at the proxy too. Serve uploads from outside the web root or another domain, with their real
`Content-Type` and `X-Content-Type-Options: nosniff`.

## Money and limits

- A payment is true when the **server** has asked the provider: amount, receiver, which order, not used before (a unique
  column). Never from what the browser says. A webhook: check its signature, and make a repeat harmless.
- Rate limits on login, password reset, search and anything that costs money per call: by user and by address. Behind a
  proxy, take the address the framework is told to trust, not any header.

## Before release

- Lock file committed, `npm ci` in CI, `npm audit` read (not `--force` blindly).
- Content Security Policy starting strict. **Next.js:** a bare `script-src 'self'` blocks its own inline scripts. Use the
  nonce setup from its docs (`proxy.ts` from 16; pages then render per request) or their policy without nonces, which
  keeps `'unsafe-inline'`.
- Tests that try the forbidden: no login → 401, someone else's thing → 403 or 404, bad input → 400, too many → 429
  (against a test copy, never the live site).

# Hosting and the machines around the code

From ECC `security-review/cloud-infrastructure-security.md` (229a81a, MIT, `../LICENSE-ECC.txt`), shortened. Some switches
below cost money on some plans: name the price before turning one on.

- **Owners' accounts** (host, domain, database, GitHub): two-step login, one person one account, unused keys deleted.
- **Least needed:** a service gets the few actions on the few things it uses, never `*`. Short-lived tokens (OIDC, roles)
  where the host offers them, instead of long-lived keys.
- **Secrets:** the host's environment variables are enough for a small project; a secrets manager when several people or
  services share them and they must change without a release.
- **Database:** not open to the internet; only the app reaches it. A hosted one that is open by design (Supabase) is
  guarded by its row rules: see [code](code.md).
- **File storage:** public access blocked unless the files are meant for everyone; check the bucket's policy **and** who
  else was given rights over it.
- **CI:** each job gets only the rights it needs; actions of others pinned to a full commit SHA (a tag can be moved to
  other code), images to a digest; `npm ci`; a secret scanner, once over the whole history and then on every push.
  A scan that could not run must fail the job, not pass it.
- **Edge (Cloudflare and the like):** TLS «Full (strict)», managed firewall rules, rate limits on login and API.
- **Logs:** failed logins and admin actions kept, an alert someone will read, nothing secret inside.
- **Backups:** automatic, deletion protection on the live database, and **one restore tried**. An untried backup is a hope.

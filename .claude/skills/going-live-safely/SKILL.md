---
name: going-live-safely
description: Use when a site or app with logins, uploads, payments or an AI that can act is built, checked for holes or about to go live, or a live database must change - حماية الموقع، ثغرات. Not for putting it online (`deploying-web-games-render`) or playing it through (`web-game-playtest`).
---

# Going live safely · قبل ما يصير الموقع مباشر

From [affaan-m/ECC](https://github.com/affaan-m/ECC) (229a81a, 2027-01-01, MIT, `LICENSE-ECC.txt`): its security review,
cloud checklist, outside audit, database migration and agent hardening pages, told shorter in our words. The database,
upload and folder claims were tried here (PostgreSQL 16, sharp 0.35.6); two faults in their migration examples are put
right. The page on the first hour comes from addyosmani/agent-skills, its source stands on it.

## Which page

| The work | Open |
|---|---|
| Writing or reviewing logins, forms, uploads, payments, APIs | [code](references/code.md) |
| Changing tables that already hold people's data | [database](references/database.md) |
| Looking at a site from outside, before or after it goes live | [site](references/site.md) |
| Hosting, secrets, CI, file storage, backups | [cloud](references/cloud.md) |
| A model that reads strangers' text and can act; a project folder from a stranger | [ai-tools](references/ai-tools.md) |
| The hour it goes live and the days after: way back, log, alarms; deleting files by a computed path | [after](references/after.md) |

## What goes wrong most, and quietly

1. **A row rule is not a column rule.** «Users edit their own row» also lets them set their own `role`.
2. **Check where the act happens,** on the server: who asks, and may they do this to this thing. A hidden button, a line
   in a prompt or a check in the browser is not a check.
3. **A `SameSite=Lax` cookie still travels from sibling subdomains.** Anything that changes data needs a CSRF defence.
4. **An upload is not what its name or type says.** Decode it and encode it again.
5. **A key that reached git or the browser is spent.** Change it; deleting the line does not help.
6. **A check nobody saw fail proves nothing.** Try the forbidden thing and watch it be refused.

## Telling the person

- Only what was tried is called checked; name what was not. From outside nobody can see who may read whose data.
- For each finding: where, what a stranger could do with it, the fix, and how it was seen to work after.
- Their own site, or one whose owner asked. Nothing is tried on anyone else's.
- Ask before anything that runs against their live database or costs money.

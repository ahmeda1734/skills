# The first hour, and the days after

From `shipping-and-launch`, `observability-and-instrumentation` and `security-and-hardening` of
[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (abeb209, MIT, `../../WORK-SKILLS-LICENSES`), cut down
to what a site with one or two owners needs, in our words. The guarded delete is ours, tried on 13 cases.

## Before: the way back

- Written down: which version was live, how one gets back to it, in how many minutes. Tried once.
- The old program must be able to run with the new tables: [database](database.md). Otherwise there is no way back.
- A risky new part has a switch of its own, off at first. Off for everybody, on for the owner, then for all. Two weeks later
  the switch and the old part go.
- Not on the evening before a holiday.

## So that one can see what happened

- **A line for each event, always under the same name,** with fields instead of a sentence:
  `{"event":"payment_failed","request":"7f3a","code":"card_declined","try":2}`. Three that can be searched beat three hundred
  sentences.
- **A number for each request,** made at the door, in every line, and shown to the customer: «صار خلل، رقمه 7f3a». With it
  one finds their case in a minute.
- Only chosen fields. No passwords, keys, card numbers or whole messages.
- **An address that says «I am alive»** (`/health`), light and without secrets. Whether the database answers is asked
  separately, or a slow database makes the host restart a healthy program again and again.

## The first hour

1. `/health` answers 200.
2. The main way by hand, on a real phone: choose, order, pay with the provider's test mode or a small real order.
3. Look through the log: a kind of error that was not there before?
4. Errors and speed next to the numbers from before.

**Back at once** when the main way is broken, data comes out wrong, errors have doubled or a hole shows up. The reason is
looked for afterwards, in peace.

## The days after

An alarm is about what people feel: orders fail, a page takes longer than three seconds, no order for hours when there
always are some. Not about a busy processor. Each says what it means and where to look first. Each was set off once on
purpose. One that nobody acts on is deleted, or soon none is read.

## Deleting by a path the program worked out

One wrong or empty value, and the folder above goes too. The place where the value came from proves nothing about who wrote
it. Three conditions, all before the act: below an allowed folder, never that folder itself, and proof that it belongs to
the one who asks. If one fails: stop and log, never «then the folder above».

```js
import { readFile, realpath, rm } from 'node:fs/promises'
import { isAbsolute, join, relative } from 'node:path'

export async function removeOwned(target, owner, roots) {          // roots: written in the code, never worked out
  if (!owner || !isAbsolute(target ?? '')) throw new Error('refused: no owner, or not a full path')
  const real = await realpath(target)                              // follows links
  const below = (await Promise.all(roots.map(r => realpath(r)))).some(root => {
    const rest = relative(root, real)
    return rest && !rest.startsWith('..') && !isAbsolute(rest)     // empty: the folder itself
  })
  if (!below) throw new Error(`refused: ${real} is not below an allowed folder`)
  const mark = await readFile(join(real, '.owner'), 'utf8').catch(() => '')
  if (mark.trim() !== owner) throw new Error(`refused: ${real} does not belong to ${owner}`)
  await rm(real, { recursive: true })
}
```

`.owner` is written by the server when it makes the folder, and `owner` comes from the login, not from the request. Where
the files have a row in the database, that row is the proof and the mark is not needed. Somebody who can write into the
allowed folder can forge the mark, and can swap a folder between check and act: on a disk shared with strangers this is not
enough.

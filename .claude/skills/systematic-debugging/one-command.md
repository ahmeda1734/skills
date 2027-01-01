# One command that goes red

From `diagnosing-bugs` of [mattpocock/skills](https://github.com/mattpocock/skills) (558baad) and `debugging-and-error-recovery`
of [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (abeb209), both MIT (`../WORK-SKILLS-LICENSES`), told
shorter in our words. The bisect rules and the table of runs were tried and worked out here.

For a bug that is hard to catch, comes and goes, or came at some point nobody knows.

## Before any theory

**One command, already run, that fails because of exactly this bug** and passes once it is gone. Reading code to find a
theory before it exists is the mistake this page is for. It is good when

- it checks what the person described, not merely «no crash», and not another fault nearby;
- it says the same each time, in seconds, without anybody clicking.

Ways to build it, the first that fits: a test; a request to the running program; the program with a saved input, compared
with a known good output; a browser script that looks at page, console and network; a saved real message played again; a
small piece of the system alone; a thousand random inputs; the old and the new version side by side; the person clicking
after a written list, as the last one.

Then sharpen it: leave out what it does not need, check the exact symptom, fix clock, random seed and network.

None can be built? Say so, with what was tried, and ask for one thing: the place where it happens, a recording or log, or a
yes to log more where it runs. Keys, logins and names are blacked out before anything is shown or saved.

## It comes and goes

Do not wait for it, make it more frequent: run it in a loop, several at once, slow the machine down, put a pause where two
things could overlap. At one in two it can be worked on, at one in a hundred it cannot. The rate also says when a fix may be
believed:

| It failed in | Green runs in a row before «gone» means something (95 %) |
|---|---|
| 1 of 2 | 5 |
| 1 of 10 | 29 |
| 1 of 100 | 299 |

## It worked before

```bash
git bisect start HEAD KNOWN_GOOD
git bisect run sh -c 'BUILD || exit 125; TEST'      # 0 good, 125 cannot be tried here, anything else bad
git bisect reset
```

Leave a newly written test uncommitted while this runs. Committed, it is missing in the older versions, and the search
names an innocent commit (tried: the one that added the test, or the one right after the good version).

## Smaller, then guesses

1. Take away data, settings and steps one at a time and run the command after each. Done when nothing can go without the
   bug going too. That small case becomes the test that stays.
2. **Three to five guesses in order of likelihood, before the first is tried.** One alone blinds. Each says what would
   follow: «if it is the cache, it is gone with the cache off». One that predicts nothing is dropped. Show the person the
   list: they often know which was ruled out yesterday.
3. One guess, one change, one run. Every line of logging carries the same mark, `[DEBUG-a4f2]`, so that one search finds
   all of them at the end.

## Done

The command is green on the whole, not only on the small case; the test failed before the fix; the search for the mark finds
nothing; the guess that was right stands in the commit. If there is no place where a test could catch it as it really
happened, that is a finding too: say it.

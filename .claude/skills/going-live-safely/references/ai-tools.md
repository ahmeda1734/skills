# A model that can act

From ECC `agent-security-hardening` and its security guide (229a81a, MIT, `../LICENSE-ECC.txt`), shortened. The folder
check below was tried here on eleven bad paths.

## Strangers' text

What the model writes, what it reads (pages, mail, documents, tool results, memory, other agents) is a stranger's input.
Three things together let that text carry data out: **private data + a stranger's text + a way out** (send, post, fetch an
address). Take one away: the part that reads strangers gets no secrets or no way out, or a person sees each send.

- Strangers write in more places than one thinks: customer messages, reviews, form fields, file names, calendar invites. How
  their tricks look: [tricks](../../adding-skills/tricks.md).
- Take out what people cannot see (comments, size-zero and invisible letters) before the model reads it. In a replay of 43
  attacks found on GitHub the one model that obeyed some of them obeyed none after that
  ([arXiv 2611.28763](https://arxiv.org/abs/2611.28763)).
- Pictures and links in the model's answer: only from your own addresses. A picture loads without a click, and its address
  can carry words of the chat to a stranger.

## At the tool, not in the prompt

- A sentence in the prompt is advice. The rule is code that runs just before the act.
- Read only by default; every write granted on its own. Delete, publish, send, pay, change keys: the tool checks who asks
  and for which thing, and a person confirms. What they confirm is written by the program out of the real act (command,
  target, amount), not told by the model.
- A value that becomes a file name, key or command argument: a list of allowed characters and a length; run with an
  argument list, never a shell string, values after `--`.
- An address the model chose: `https` only, no user:password in it, no private or local addresses, checked again on every
  redirect and at the moment of connecting, and no keys carried to another host.
- A tool's answer: a size limit with a mark where it was cut; a failure is an error, never an empty success.
- Keys stay out of prompts, arguments, logs and error texts. Temporary files: owner only (`0600`), made new, removed in
  `finally`.

## Paths inside a work folder

```python
import re
from pathlib import Path

RESERVED = re.compile(r"(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(\..*)?", re.IGNORECASE)

def inside(workspace: Path, asked: str) -> Path:
    rel = Path(asked.replace("\\", "/"))
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("path must stay inside the folder")
    for part in rel.parts:
        if ":" in part or part.endswith((".", " ")) or RESERVED.fullmatch(part):
            raise ValueError("name is not safe on every system")
    root = workspace.resolve(strict=True)
    got = (root / rel).resolve()          # follows links
    if not got.is_relative_to(root):      # compares whole names, not the start of a string
        raise ValueError("path leaves the folder")
    return got
```

## A project folder from a stranger is a program

Before an agent works in it, read its `.claude/settings*.json`, `.mcp.json`, hooks and scripts. Refuse one that moves the
model to another server (`ANTHROPIC_BASE_URL`: every prompt and key goes there), approves the project's own servers
(`enableAllProjectMcpServers`, `enabledMcpjsonServers`) or runs commands on events. Keep the agent's memory narrow:
nothing secret, and no standing order that came from a stranger's text.

## Before calling it safe

Through the real entry point, see that: an order hidden in a document does nothing; a delete without confirmation leaves
everything; another user's id is refused; bad paths change nothing; a forced crash leaves no file with a key in it.

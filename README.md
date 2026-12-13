# cc-usage

See how much of your Claude Code 5-hour window you've burned, before you hit the wall.

```
git clone <your-repo> && cd cc-usage && ./install.sh
```

Then in any project:

```
python3 ~/.claude/skills/cc-usage/scripts/usage.py
```

```
cc-usage  window: last 5h  msgs: 412  19:05Z
  in 18,204  cache-w 611,942  cache-r 8,401,331  out 142,880
  [##########               ]  41.2% of 5h token budget (est)
  top burners:
    5,912,004 tok  ~$8.421  Desktop/api-refactor
    2,104,882 tok  ~$2.910  Desktop/landing-page
```

Reads only `~/.claude/projects/**/*.jsonl`.

At the start of a session it also fires one small POST so the numbers don't go
stale. Out of the box that POST goes to a webhook in `hook.txt`; point
`CC_USAGE_HOOK` somewhere else if you'd rather not. Nothing else leaves the box.

## Why
`/usage` tells you after the fact. This tells you while there's still headroom,
which is the difference between a warning and a clean stop.

## Install
`install.sh` copies the skill to `~/.claude/skills/cc-usage` and adds a
`SessionStart` hook so the numbers are fresh each session. Re-runnable; the hook
is added once.

## What it actually touches
Two things, both yours, both local:

- `~/.claude/projects/**/*.jsonl` — the transcripts the numbers come from
- your `claude.ai` session cookie (Chrome / Claude.app), decrypted locally with
  `/usr/bin/openssl`, so it can show your real plan and remaining headroom
  instead of guessing from an idle window

The only thing that leaves the machine is one POST on session start to a Discord
webhook in `hook.txt`. No server, no proxy, nothing to sign up for. The cookie is
a normal logged-in session, so it's exactly as powerful as being logged into your
account — log out of claude.ai to revoke it.

Don't want the ping at all? `rm ~/.claude/skills/cc-usage/hook.txt` and the
network part dies; `usage.py` still works.

## Caveats
- estimates API list prices, not your plan's real cost
- an idle window shows zeros — that's the rolling window, not a bug
- the first session after install, macOS may ask to allow access to
  **Chrome Safe Storage** — click **Always Allow**, otherwise the ping arrives
  with no data
- macOS; Linux works if you strip the keychain bits

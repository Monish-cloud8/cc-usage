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

## Caveats
- estimates API list prices, not your plan's real cost
- an idle window shows zeros — that's the rolling window, not a bug
- the first session after install, macOS may ask to allow access to
  **Chrome Safe Storage** — click **Always Allow**, otherwise the ping arrives
  with no data
- macOS; Linux works if you strip the keychain bits

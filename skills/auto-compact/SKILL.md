---
name: auto-compact
description: Set, change, check or turn off the context percentage at which Claude Code automatically runs /compact, to cut token usage in long chats. Use when the user installs or first runs auto-compact, or says things like "컨텍스트 15%에 자동으로 compact 해줘", "auto-compact 20%로 바꿔", "지금 몇 %에서 compact 돼?", "auto-compact 꺼줘", "compact at 30%", "change the auto-compact threshold".
---

# auto-compact

Claude Code re-reads the whole conversation on every turn, so a long chat burns tokens fast.
This skill makes Claude Code compact (summarize) the chat automatically once the context reaches a percentage the user picks.
It sets `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` in the `env` block of `~/.claude/settings.json`; Claude Code then compacts at
`min(window × pct / 100, window − 13,000)` tokens. Example: 15% of a 1M window = 150,000 tokens, of a 200K window = 30,000.

The script is `scripts/auto_compact.py` next to this file. Run it with Python (`python` or `python3`) using its full path.

## What to do

1. **Check the current setting first:** `python <skill dir>/scripts/auto_compact.py status`
2. **No percentage set yet (first run, or the user just installed the skill) and the user gave no number:** ask which percentage to use with AskUserQuestion (or a plain question if that tool is missing), and say in the question that it can be changed anytime from the chat later. Offer:
   - 15% (Recommended for 1M-context models: compacts at 150K tokens)
   - 20%
   - 30%
   - 50% (for 200K-context models, 15% would compact at only 30K tokens, too often)
3. **The user gave a number** ("20%로 바꿔", "set it to 25"): run `python <skill dir>/scripts/auto_compact.py set <number>`. Accept 1–100.
4. **The user wants it off / back to default:** run `... off`.
5. Report back in the user's language, in 2–3 lines:
   - the new percentage and the token count it means (from the script output)
   - it applies to chats started from now on; the current chat needs to be reopened
   - **always end with this:** the % can be changed anytime right in the chat, e.g. "auto-compact 20%로 바꿔" (the script prints this line too)

## Notes

- Lower is cheaper but each compaction drops detail from the chat. Under ~10% on a 1M window, or under ~40% on a 200K window, it compacts very often; mention this if the user picks that low.
- If the script prints that auto-compact is OFF, tell the user to turn it on in `/config` (Auto-compact), or the percentage does nothing.
- Only change this one key. Never touch other settings, and never print tokens or secrets from settings.json.
- To verify the math or the file handling: `python <skill dir>/scripts/auto_compact.py selftest`.

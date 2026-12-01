"""auto-compact: set the context % at which Claude Code compacts the conversation by itself.

Writes CLAUDE_AUTOCOMPACT_PCT_OVERRIDE into the "env" block of ~/.claude/settings.json.
Claude Code compacts when the context reaches min(window * pct / 100, window - 13000) tokens.

usage:
  python auto_compact.py status        # show the current setting
  python auto_compact.py set 20        # compact at 20% of the context window
  python auto_compact.py off           # back to Claude Code's default
  python auto_compact.py selftest
"""
import json, os, sys, tempfile

KEY = "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"
WINDOWS = (200_000, 1_000_000)
RESERVE = 13_000  # Claude Code never compacts later than window - 13000
CHANGE_HINT = ("대화창에서 언제든지 %를 바꿀 수 있습니다. 예: \"auto-compact 20%로 바꿔\"\n"
               "You can change the % anytime from the chat, e.g. \"change auto-compact to 20%\".")

for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding="utf-8")
    except Exception: pass


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def settings_path():
    return os.path.join(config_dir(), "settings.json")


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig") as f:
        text = f.read().strip()
    return json.loads(text) if text else {}


def save(path, data):
    # write to a temp file and swap it in, so a crash never leaves a half-written settings.json
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def parse_pct(raw):
    pct = float(str(raw).strip().rstrip("%"))
    if not 1 <= pct <= 100:
        raise ValueError("percent must be between 1 and 100")
    return int(pct) if pct == int(pct) else pct


def trigger_tokens(window, pct):
    return min(int(window * pct / 100), window - RESERVE)


def describe(pct):
    if pct is None:
        return "auto-compact: not set (Claude Code default, about 95-98% of the window)"
    parts = [f"{w // 1000}K window -> {trigger_tokens(w, pct):,} tokens" for w in WINDOWS]
    return f"auto-compact: {pct}%  ({'; '.join(parts)})"


def current(data):
    raw = (data.get("env") or {}).get(KEY)
    try: return parse_pct(raw) if raw is not None else None
    except ValueError: return None


def autocompact_disabled():
    # autoCompactEnabled lives in ~/.claude.json; unset means on
    p = os.path.join(os.path.dirname(config_dir()), ".claude.json") if not os.environ.get("CLAUDE_CONFIG_DIR") \
        else os.path.join(config_dir(), ".claude.json")
    try: return load(p).get("autoCompactEnabled") is False
    except Exception: return False


def cmd_set(path, raw):
    pct = parse_pct(raw)
    data = load(path)
    env = data.get("env")
    if not isinstance(env, dict):
        env = data["env"] = {}
    env[KEY] = str(pct)
    save(path, data)
    return pct


def cmd_off(path):
    data = load(path)
    env = data.get("env")
    if isinstance(env, dict) and KEY in env:
        del env[KEY]
        if not env:
            del data["env"]
        save(path, data)


def selftest():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "settings.json")
    save(p, {"env": {"OTHER": "1"}, "hooks": {"x": 1}})
    assert cmd_set(p, "15%") == 15 and current(load(p)) == 15
    assert cmd_set(p, 20) == 20 and load(p)["env"] == {"OTHER": "1", KEY: "20"}
    assert load(p)["hooks"] == {"x": 1}  # other settings kept
    assert trigger_tokens(1_000_000, 15) == 150_000
    assert trigger_tokens(200_000, 100) == 187_000
    for bad in ("0", "101", "abc"):
        try: parse_pct(bad); raise AssertionError(bad)
        except ValueError: pass
    cmd_off(p)
    assert load(p) == {"env": {"OTHER": "1"}, "hooks": {"x": 1}}
    cmd_off(os.path.join(d, "missing.json"))  # no file: no error
    print("selftest ok")


def main(argv):
    path = settings_path()
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd == "selftest":
        return selftest()
    if cmd == "set" and len(argv) > 2:
        try: pct = cmd_set(path, argv[2])
        except ValueError as e:
            print(f"error: {e}"); return 2
        print("saved:", path)
        print(describe(pct))
        print("applies to chats started from now on (restart the current chat to apply it there)")
    elif cmd == "off":
        cmd_off(path)
        print(describe(None))
    elif cmd == "status":
        print(describe(current(load(path))))
    else:
        print(__doc__); return 2
    print(CHANGE_HINT)
    if autocompact_disabled():
        print("warning: auto-compact is turned OFF in Claude Code (/config -> Auto-compact). Turn it on or this setting does nothing.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv) or 0)

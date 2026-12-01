# auto-compact (Claude Code skill)

**Claude Code 사용량을 획기적으로 아끼는 방법.** 긴 채팅에서 토큰 사용량을 줄이는 스킬입니다. 컨텍스트가 정한 %에 닿으면 Claude Code가 대화를 **자동으로 `/compact`(요약)** 합니다.
Claude Code는 매 턴마다 대화 전체를 다시 읽기 때문에, 대화를 일찍 요약할수록 이후 턴에서 쓰는 토큰이 줄어듭니다.

A game-changing way to save Claude Code usage: a skill that cuts token usage by auto-compacting the conversation at a context percentage you choose, and lets you change it anytime from the chat.

## 설치 / Install

```bash
npx skills add chonaldo-cho/auto-compact-skill -g
```

또는 `skills/auto-compact` 폴더를 `~/.claude/skills/`에 복사합니다. Python 3이 필요합니다.

## 사용 / Usage

채팅에 이렇게 말하면 됩니다:

| 말하기 | 동작 |
|---|---|
| "auto-compact 설정해줘" (처음) | 몇 %에서 compact할지 물어봄 (15% / 20% / 30% / 50%) |
| "컨텍스트 15%에 자동으로 compact 해줘" | 15%로 설정 |
| "auto-compact 20%로 바꿔" | 20%로 변경 |
| "지금 몇 %야?" | 현재 설정과 토큰 수 표시 |
| "auto-compact 꺼줘" | 기본값으로 되돌림 |

- 기준은 모델의 컨텍스트 창입니다. 1M 창에서 15%는 150,000토큰, 200K 창에서 15%는 30,000토큰입니다.
- **새로 시작하는 채팅부터** 적용됩니다.
- 너무 낮게 잡으면 자주 요약해서 앞 내용의 세부가 빠집니다. 1M 창은 15~30%, 200K 창은 50% 이상을 권합니다.

## 원리 / How it works

`~/.claude/settings.json`의 `env`에 `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`를 씁니다. 다른 설정은 건드리지 않습니다.
Claude Code는 `min(창 × % / 100, 창 − 13,000)` 토큰에서 자동 compact를 합니다. 이 값은 Claude Code 내부 환경 변수라서, 앞으로 버전이 바뀌면 동작이 달라질 수 있습니다.

```bash
python skills/auto-compact/scripts/auto_compact.py status
python skills/auto-compact/scripts/auto_compact.py set 20
python skills/auto-compact/scripts/auto_compact.py off
python skills/auto-compact/scripts/auto_compact.py selftest
```

## License

MIT

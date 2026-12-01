# auto-compact (Claude Code skill)

**Claude Code 사용량을 획기적으로 아끼는 방법.** 긴 채팅에서 토큰 사용량을 줄이는 스킬입니다. 컨텍스트가 정한 %에 닿으면 Claude Code가 대화를 **자동으로 `/compact`(요약)** 합니다.
Claude Code는 매 턴마다 대화 전체를 다시 읽기 때문에, 대화를 일찍 요약할수록 이후 턴에서 쓰는 토큰이 줄어듭니다.

A game-changing way to save Claude Code usage: a skill that cuts token usage by auto-compacting the conversation at a context percentage you choose, and lets you change it anytime from the chat.

## 왜 써야 하나요? / Why

1. **사용량이 오래 갑니다.** Claude Code는 답할 때마다 채팅의 앞 내용을 전부 다시 읽습니다. 기본값은 창이 거의 찰 때(약 95%)에야 요약하지만, 이 스킬로 15%처럼 일찍 요약하면 매번 다시 읽는 양이 작게 유지되어 같은 요금제로 더 오래 쓸 수 있습니다.
2. **설정 파일을 몰라도 됩니다.** `settings.json`을 직접 고칠 필요 없이 채팅에서 "15%로 해줘"라고 말하면 끝입니다.
3. **언제든 채팅에서 바꿀 수 있습니다.** "auto-compact 20%로 바꿔", "지금 몇 %야?", "꺼줘".
4. **경고나 새 채팅 인계가 필요 없습니다.** 채팅이 길어지면 알아서 요약합니다.
5. **다른 설정은 건드리지 않습니다.** 한 줄만 바꾸고, 저장 중 꺼져도 설정 파일이 깨지지 않습니다.

> 단점: 요약할 때마다 앞 대화의 세부가 조금씩 빠집니다. 너무 낮게 잡으면 앞 내용을 자주 잊습니다.

1. **Your usage lasts longer.** Claude Code re-reads the whole chat on every reply. By default it only compacts near the end of the window (~95%); compacting early (e.g. 15%) keeps each re-read small, so the same plan goes further.
2. **No config editing.** Just say "set auto-compact to 15%" in the chat.
3. **Change it anytime from the chat:** "change auto-compact to 20%", "what's the current %?", "turn it off".
4. **No warnings or manual handoffs.** Long chats get summarized on their own.
5. **Touches nothing else.** It changes one key and writes the file atomically.

> Trade-off: each compaction drops some detail from earlier in the chat; set it too low and Claude forgets more often.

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

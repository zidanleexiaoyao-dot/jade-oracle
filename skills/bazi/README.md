# Bazi skill pack (combined)

Calculator from the zip pack + reading workflow from the installed Grok 八字大师 skill.

- **Pillars** come from `scripts/paipan.py` (or a chart the user pasted). The model must not invent 四柱.
- **Interpretation** follows 令/地/势 → 格局喜用 → 十神 → 人生维 → 大运流年 → 已发生事件校验.
- Broken references from the old installed skill (`prompt-template.md`, `tiangan-dizhi.md`) are replaced by real files in `references/`.

```
bazi/
  SKILL.md
  README.md
  SOURCE.md
  scripts/paipan.py
  scripts/test_paipan.py
  scripts/requirements.txt
  references/
    ethics.md
    ganzhi-tables.md
    strength-and-yongshen.md
    interpretation.md
    clashes-and-combinations.md
    luck-cycles.md
    examples.md
```

## Install

Unzip so you see `bazi/SKILL.md`, not `bazi/bazi/SKILL.md`.

| Tool | Folder |
|---|---|
| Claude Code (all projects) | `~/.claude/skills/bazi/` |
| Claude Code (one repo) | `.claude/skills/bazi/` |
| Cursor | `.cursor/skills/bazi/` |
| Codex | `~/.codex/skills/bazi/` |
| Grok (this environment) | already installed as the `bazi` server skill |

Then:

```bash
pip install lunar_python
python3 bazi/scripts/test_paipan.py
```

You want `ALL PASSED`. New session after copy.

## Use

> 用 bazi skill 排盘。公历 1990年1月1日 12:00，北京，乾造。

The agent should echo the data, wait for OK, run `paipan.py`, then interpret in the eight-section template. If it recites pillars without the script (and you did not paste a chart), stop it.

## School flags

- Default 夜子时: day pillar stays; hour stem from **today’s** day stem.
- Lu Zhiji / 6tail late-Zi option: `--night-zi-time-gan next`. Only from 23:00 to midnight, take the hour stem from the next day; keep the day pillar unchanged.
- 巳 hidden-stem order remains 丙、戊、庚 (main, middle, residual qi), as in older releases; Lu Zhiji’s notes list 丙、庚、戊.
- True solar time: `auto` (warn). Force: `--true-solar on` (needs longitude).

Calendar math: [lunar_python](https://github.com/6tail/lunar-python) (6tail).

# Jade Oracle

Jade Oracle is a skills-only plugin for exploring **BaZi / Four Pillars (四柱八字)** and the history of traditional Chinese divination. The BaZi skill separates calendar calculations from interpretation: use the Python calculator or a chart supplied by the reader, spell out the chosen convention, and don't invent a birth hour.

## What's included

- [`skills/instructions/`](skills/instructions/) — the plugin's conversational guidance.
- [`skills/bazi/`](skills/bazi/) — chart calculator, interpretation workflow, references, and regression tests.
- [`skills/bazi/SOURCE.md`](skills/bazi/SOURCE.md) — provenance and bibliography. The notes are summaries and study aids, not copies of the cited books.

BaZi is the only dedicated chart engine bundled here. The profile mentions other traditions, but this source package does not include separate Zi Wei Dou Shu or Liu Yao calculators, a hosted API, or an external account integration.

## Try the chart calculator

From the repository root, in a Python environment:

```sh
python -m pip install -r skills/bazi/scripts/requirements.txt
python skills/bazi/scripts/paipan.py --date 1990-01-01 --time 12:00 --timezone Asia/Shanghai --sex male --both
```

If your Python environment does not have IANA time-zone data (common on Windows), install `tzdata` in that environment. For an unknown birth hour, use `--hour-unknown` instead of `--time`.

The documented default keeps the same date and uses the current day's stem for late Zi hour (23:00–00:00). If you prefer 陆氏夜子时, pass `--night-zi-time-gan next` to use the next day's stem for the **hour only**. The 巳 hidden-stem order is **丙、戊、庚** in this release. The Lu companion score is a separate optional analysis and does not change the four pillars.

## Run the tests

```sh
python -X utf8 skills/bazi/scripts/test_paipan.py
python -X utf8 skills/bazi/scripts/test_lu_companion_analysis.py
```

The calculator runs locally. If you use it through an assistant, avoid entering real birth details unless you are comfortable with that assistant's data handling. Treat the interpretations as cultural and reflective material, not scientific predictions or medical, legal, or financial advice.

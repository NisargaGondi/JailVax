# Jailbreak transcripts

| Path | Description |
|------|-------------|
| `combined/` | Attack runs **before** JailVax (`*_combined.json`) and **after** (`*_combined_jailvax.json`) |
| `verified/` | Per-attack JSON logs with JailVax middleware annotations (`crescendo/`, `fitd/`, `gcg/`) |
| `combined/pair_transcripts_combined.json` | PAIR attack batch export |

Regenerate verified outputs:

```bash
python evaluation/scripts/run_replay.py --resume
```

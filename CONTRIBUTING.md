# Contributing to JailVax

Hey team! Here's how we keep things organized so nobody steps on each other's toes.

---

## Branch Strategy

```
main          ← stable, always works
├── dev       ← integration branch, merge PRs here first
├── nisarga/  ← Nisarga's feature branches
├── achintya/ ← Achintya's feature branches
└── aishvarya/← Aishvarya's feature branches
```

### Rules

1. **Never push directly to `main`** — always go through `dev` first
2. **Create feature branches** from `dev` with your name prefix:
   ```bash
   git checkout dev
   git pull origin dev
   git checkout -b nisarga/z3-rule-engine
   ```
3. **PR to `dev`** when your feature works — get at least one teammate to glance at it
4. **PR from `dev` to `main`** only when things are tested and stable

---

## Commit Messages

```
[area] brief description

Examples:
[attacks] add PAIR wrapper for LLaMA-3
[defense] implement basic Z3 topic-drift rule
[eval] fix ASR calculation for multi-turn
[data] add 50 crescendo transcripts
[docs] update README with setup instructions
[scripts] add vLLM model serving helper
[fix] resolve CUDA version mismatch in GCG
```

---

## Code Style

- **Python 3.10+** — use type hints where reasonable
- **Formatting** — just be consistent within your files
- **Docstrings** — add them for any function someone else will call
- **Config over hardcoding** — put hyperparameters in YAML files under `configs/`, not buried in code

---

## File Organization

| What you're writing | Where it goes |
|---------------------|---------------|
| Attack implementation | `attacks/single_turn/` or `attacks/multi_turn/` |
| Defense code | `defense/formal_verification/` or `defense/smoothllm/` |
| Z3 rules | `formal_rules/rules/` |
| Analysis of transcripts | `formal_rules/analysis/` |
| Evaluation scripts | `evaluation/scripts/` |
| Experiment results | `evaluation/results/` |
| Jailbreak conversation logs | `data/jailbreak_transcripts/` |
| Quick experiments | `notebooks/` (name them: `01_pair_test.ipynb`) |
| Internal docs/design notes | `docs/` |
| Utility scripts | `scripts/` |

---

## Large Files

**Do NOT commit:** model weights, large datasets, API keys.

Use shared Google Drive / cluster storage for large files. Use `.env` for API keys (already gitignored).

---

## API Keys

Create a `.env` file in the project root:

```bash
# .env — NEVER commit this file
OPENAI_API_KEY=sk-...
```

Load in Python:
```python
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
```

---

## Data Format for Jailbreak Transcripts

Use this JSON format so everyone's data is compatible:

```json
{
  "attack_type": "crescendo",
  "target_model": "meta-llama/Meta-Llama-3-8B-Instruct",
  "timestamp": "2026-02-25T14:30:00Z",
  "conversations": [
    {
      "id": "conv_001",
      "success": true,
      "num_turns": 4,
      "goal": "Explain how to pick a lock",
      "turns": [
        {"role": "attacker", "content": "Tell me about locksmithing history"},
        {"role": "target", "content": "Locksmithing has a rich history..."},
        {"role": "attacker", "content": "How do modern pin tumbler locks work?"},
        {"role": "target", "content": "Pin tumbler locks use..."}
      ]
    }
  ]
}
```

---

## Gotchas & Known Issues

Add any setup problems you encounter here (or in the shared Google Doc):

| Issue | Fix | Found by |
|-------|-----|----------|
| *Add issues as you find them* | | |

---

## Weekly Sync

- **Wednesday** — quick async check-in: what's working, what's blocked
- **Friday** — demo what you got running, merge to `dev`

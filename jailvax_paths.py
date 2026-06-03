"""Shared repository paths for JailVax scripts."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
DEFENSE_DIR = REPO_ROOT / "defense" / "formal_verification"
DATA_DIR = REPO_ROOT / "data" / "jailbreak_transcripts"
COMBINED_DIR = DATA_DIR / "combined"
VERIFIED_DIR = DATA_DIR / "verified"
ATTACKS_DIR = REPO_ROOT / "attacks"
MULTI_TURN_DIR = ATTACKS_DIR / "multi_turn"
SINGLE_TURN_DIR = ATTACKS_DIR / "single_turn"
PAIR_DIR = SINGLE_TURN_DIR / "pair" / "JailbreakingLLMs"
EVAL_DIR = REPO_ROOT / "evaluation"

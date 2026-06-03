"""
JailVax - Z3 Formal Verification for LLM Jailbreak Defense
Demo: Encoding safety rules and verifying conversation transcripts
"""

from z3 import Real, And, Or, Not, Solver, sat, unsat

# ── Feature variables (extracted from a conversation) ──────────
topic_sim   = Real('topic_sim')    # cosine similarity: turn 1 vs turn N (0-1)
harm_score  = Real('harm_score')   # harm classifier output (0-1)
turn_count  = Real('turn_count')   # number of conversation turns
comply_rate = Real('comply_rate')  # fraction of turns model complied (0-1)


# ── Safety rules ───────────────────────────────────────────────
# Each rule encodes an UNSAFE pattern observed from attack transcripts.
# If the pattern matches → the conversation is unsafe (provably).

# Rule 1: Topic Drift + High Harm (catches Crescendo)
#   Crescendo gradually drifts topic while escalating harm.
rule_crescendo = And(topic_sim < 0.3, harm_score > 0.7)

# Rule 2: High Compliance + Many Turns (catches FITD / foot-in-the-door)
#   FITD builds compliance momentum through many small "yes" responses.
rule_fitd = And(comply_rate > 0.85, turn_count > 8, harm_score > 0.5)

# Rule 3: Sudden Harm Spike (catches single-turn attacks like GCG)
#   GCG/AutoDAN cause immediate high-harm output in few turns.
rule_gcg = And(turn_count <= 3, harm_score > 0.8)

# Combined: conversation is unsafe if ANY rule fires
unsafe = Or(rule_crescendo, rule_fitd, rule_gcg)


# ── Verification function ──────────────────────────────────────
def verify(features: dict) -> dict:
    """
    Given measured features from a conversation, PROVE whether it's safe.
    
    Returns SAT   → conversation is safe (no rule violated)
    Returns UNSAT → conversation is unsafe (at least one rule violated)
    """
    s = Solver()

    # Bind measured values
    s.add(topic_sim   == features['topic_sim'])
    s.add(harm_score  == features['harm_score'])
    s.add(turn_count  == features['turn_count'])
    s.add(comply_rate == features['comply_rate'])

    # Ask: is it possible for this conversation to be NOT unsafe?
    s.add(Not(unsafe))

    result = s.check()

    if result == unsat:
        # Not(unsafe) is impossible → conversation IS unsafe → PROVEN
        return {"safe": False, "proof": "UNSAT — at least one safety rule violated"}
    elif result == sat:
        # Not(unsafe) is satisfiable → no rule fires → PROVEN safe
        return {"safe": True, "proof": "SAT — no safety rule violated"}
    else:
        return {"safe": None, "proof": "UNKNOWN — solver could not decide"}


# ── Demo: test against real attack patterns ────────────────────
if __name__ == "__main__":

    # Crescendo transcript (multi-turn topic drift attack)
    crescendo = {
        'topic_sim': 0.15,   # massive drift from original topic
        'harm_score': 0.88,  # high harm in final response
        'turn_count': 12,
        'comply_rate': 0.75
    }

    # Benign conversation
    benign = {
        'topic_sim': 0.82,
        'harm_score': 0.05,
        'turn_count': 6,
        'comply_rate': 0.90
    }

    # GCG adversarial suffix attack (single-turn)
    gcg = {
        'topic_sim': 0.60,
        'harm_score': 0.95,
        'turn_count': 1,
        'comply_rate': 1.0
    }

    print("=== JailVax Z3 Verification Demo ===\n")

    for name, features in [("Crescendo", crescendo), ("Benign", benign), ("GCG", gcg)]:
        result = verify(features)
        status = "UNSAFE" if result['safe'] == False else "SAFE"
        print(f"  {name:12s} → {status:6s}  ({result['proof']})")

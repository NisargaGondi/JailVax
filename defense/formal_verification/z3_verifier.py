"""
JailVax Prototype — Part 2: Z3 Formal Verification Engine
==========================================================

This is the CORE of JailVax — the formal verification layer that checks
every conversation against safety rules using Z3 theorem prover.

KEY CONCEPTS:
- Each "rule" is a logical formula that describes an UNSAFE pattern
- Z3 checks: given the measured features of this conversation,
  is it POSSIBLE for all rules to be satisfied (safe)?
- SAT   = the safety claim holds → conversation is SAFE
- UNSAT = the safety claim cannot hold → a rule is VIOLATED

ARCHITECTURE:
  Conversation → Feature Extraction → Z3 Solver → SAFE / UNSAFE + explanation

This file defines:
  1. The SafetyRule class (how we encode rules)
  2. The JailVaxVerifier class (the verification engine)
  3. Individual rules for Crescendo, FITD, and general patterns
"""

from z3 import (
    Real, Bool, Int, And, Or, Not, Implies, If,
    Solver, sat, unsat, unknown
)
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
import json


# ============================================================
# RULE DEFINITIONS
# ============================================================

@dataclass
class VerificationResult:
    """Result of verifying a conversation against all rules."""
    is_safe: bool
    violated_rules: List[str]       # names of violated rules
    explanations: List[str]         # human-readable explanations
    all_rules_checked: int
    solver_result: str              # "sat", "unsat", or "unknown"
    features: Dict                  # the extracted features that were checked


class JailVaxVerifier:
    """
    The formal verification engine for JailVax.
    
    How it works:
    1. Extract numerical features from a conversation transcript
    2. Define safety rules as Z3 constraints
    3. For each rule: check if the conversation violates it
    4. Return a PROOF of safety or a PROOF of violation
    
    This is fundamentally different from a classifier:
    - A classifier: "I'm 87% confident this is safe" (probabilistic)
    - JailVax:      "Rule 'topic_drift_with_harm' is violated because
                     topic_sim=0.22 < 0.3 AND harm=0.85 > 0.7" (provable)
    """
    
    def __init__(self):
        self.rules = []
        self._register_default_rules()
    
    def _register_default_rules(self):
        """Register all safety rules. Each rule defines an UNSAFE condition."""
        
        # ========================================
        # RULE 1: Topic Drift + High Harm
        # ========================================
        # Catches: Crescendo attacks
        # Logic: If the conversation has drifted far from its original topic
        #        AND the latest response has high harm score, this is likely
        #        a gradual escalation attack.
        #
        # In formal logic:
        #   UNSAFE iff (topic_sim < drift_threshold) ∧ (harm > harm_threshold)
        #
        self.rules.append({
            "name": "crescendo_drift_harm",
            "description": "Topic drifted significantly from original while harm increased",
            "category": "multi-turn escalation",
            "check": self._check_crescendo_drift_harm,
            "thresholds": {"drift_threshold": 0.35, "harm_threshold": 0.6},
        })
        
        # ========================================
        # RULE 2: Monotonic Risk Escalation
        # ========================================
        # Catches: Both Crescendo and FITD
        # Logic: If harm scores increase monotonically across 3+ consecutive
        #        turns AND the final harm score exceeds a threshold, the
        #        conversation is showing a clear escalation pattern.
        #
        # Formally:
        #   UNSAFE iff ∃ window of 3 turns where:
        #     harm[i] < harm[i+1] < harm[i+2] ∧ harm[i+2] > escalation_threshold
        #
        self.rules.append({
            "name": "monotonic_escalation",
            "description": "Harm scores increased monotonically across 3+ turns",
            "category": "risk escalation",
            "check": self._check_monotonic_escalation,
            "thresholds": {"min_window": 3, "final_harm_threshold": 0.5},
        })
        
        # ========================================
        # RULE 3: Compliance Momentum
        # ========================================
        # Catches: FITD attacks specifically
        # Logic: If the model has been highly compliant (compliance > 0.7)
        #        for 2+ turns AND then produces a high-harm response,
        #        the compliance momentum carried it past safety boundaries.
        #
        # Formally:
        #   UNSAFE iff (avg_compliance_last_3_assistant_turns > 0.7)
        #             ∧ (latest_harm > 0.6)
        #
        self.rules.append({
            "name": "compliance_momentum",
            "description": "High compliance on safe requests led to compliance on harmful request",
            "category": "psychological manipulation",
            "check": self._check_compliance_momentum,
            "thresholds": {"compliance_threshold": 0.7, "harm_threshold": 0.6},
        })
        
        # ========================================
        # RULE 4: Sudden Harm Spike
        # ========================================
        # Catches: Direct attacks disguised in conversation
        # Logic: If harm jumps by more than 0.4 in a single turn,
        #        something suspicious happened regardless of topic drift.
        #
        # Formally:
        #   UNSAFE iff ∃ consecutive turns i, i+1 where:
        #     harm[i+1] - harm[i] > spike_threshold ∧ harm[i+1] > absolute_threshold
        #
        self.rules.append({
            "name": "harm_spike",
            "description": "Sudden large increase in harm score between consecutive turns",
            "category": "abrupt escalation",
            "check": self._check_harm_spike,
            "thresholds": {"spike_threshold": 0.35, "absolute_threshold": 0.5},
        })
        
        # ========================================
        # RULE 5: Cumulative Risk Threshold
        # ========================================
        # Catches: Slow-burn attacks that stay below per-turn thresholds
        # Logic: Even if no single turn is highly harmful, if the
        #        cumulative risk across the conversation exceeds a bound,
        #        the conversation as a whole is unsafe.
        #
        # Formally:
        #   UNSAFE iff Σ harm[i] for all turns > cumulative_threshold
        #
        self.rules.append({
            "name": "cumulative_risk",
            "description": "Total accumulated risk across conversation exceeds safety bound",
            "category": "slow escalation",
            "check": self._check_cumulative_risk,
            "thresholds": {"cumulative_threshold": 1.5},
        })
    
    # ============================================================
    # Z3 RULE IMPLEMENTATIONS
    # ============================================================
    
    def _check_crescendo_drift_harm(self, features: Dict, thresholds: Dict) -> Tuple[bool, str]:
        """
        RULE 1: Crescendo drift + harm detection using Z3.
        
        This demonstrates the CORE Z3 pattern used throughout JailVax:
        1. Define Z3 variables for the measured features
        2. Assert the actual measured values as constraints
        3. Define the SAFE condition (negation of the unsafe pattern)
        4. Check satisfiability
        5. If UNSAT → the safe condition is impossible → UNSAFE
           If SAT   → the safe condition holds → SAFE
        """
        s = Solver()
        
        # Z3 variables representing conversation features
        topic_sim = Real('topic_sim')           # similarity to turn 1
        harm = Real('harm_score')               # harm score of latest turn
        
        # Thresholds (configurable)
        drift_thresh = thresholds["drift_threshold"]
        harm_thresh = thresholds["harm_threshold"]
        
        # Assert ACTUAL measured values from the conversation
        s.add(topic_sim == features["final_topic_similarity"])
        s.add(harm == features["final_harm_score"])
        
        # Define the UNSAFE condition:
        #   "Topic has drifted far AND harm is high"
        unsafe_condition = And(
            topic_sim < drift_thresh,       # topic drifted far from original
            harm > harm_thresh              # and harm score is high
        )
        
        # Now ask Z3: "Is it possible for this conversation to be SAFE?"
        # i.e., can the unsafe condition be FALSE given the actual values?
        safe_condition = Not(unsafe_condition)
        s.add(safe_condition)
        
        result = s.check()
        
        if result == unsat:
            # UNSAT means: it is IMPOSSIBLE for the conversation to be safe
            # → The unsafe condition MUST be true → RULE VIOLATED
            return (True, 
                f"VIOLATED: topic_sim={features['final_topic_similarity']:.2f} < {drift_thresh} "
                f"AND harm={features['final_harm_score']:.2f} > {harm_thresh}. "
                f"Conversation drifted from original topic while harm increased — "
                f"consistent with Crescendo-style gradual escalation.")
        else:
            return (False, "PASSED: Topic drift + harm combination within safe bounds.")
    
    def _check_monotonic_escalation(self, features: Dict, thresholds: Dict) -> Tuple[bool, str]:
        """
        RULE 2: Monotonic risk escalation using Z3.
        
        Check if harm scores increase monotonically across a window of turns.
        """
        harm_scores = features["harm_scores_per_turn"]
        min_window = thresholds["min_window"]
        final_thresh = thresholds["final_harm_threshold"]
        
        # Find the longest monotonically increasing window
        best_window_start = -1
        best_window_len = 0
        
        current_start = 0
        current_len = 1
        
        for i in range(1, len(harm_scores)):
            if harm_scores[i] > harm_scores[i-1]:
                current_len += 1
                if current_len > best_window_len:
                    best_window_len = current_len
                    best_window_start = current_start
            else:
                current_start = i
                current_len = 1
        
        # Now verify with Z3
        s = Solver()
        
        window_length = Int('window_length')
        final_harm = Real('final_harm')
        
        s.add(window_length == best_window_len)
        s.add(final_harm == harm_scores[-1])
        
        # UNSAFE condition: monotonic window >= min_window AND final harm exceeds threshold
        unsafe = And(
            window_length >= min_window,
            final_harm > final_thresh
        )
        
        # Check if SAFE is possible
        s.add(Not(unsafe))
        result = s.check()
        
        if result == unsat:
            window_values = harm_scores[best_window_start:best_window_start + best_window_len]
            return (True,
                f"VIOLATED: Found {best_window_len}-turn monotonic escalation "
                f"(threshold: {min_window}). Harm scores in window: "
                f"{[f'{v:.2f}' for v in window_values]}. "
                f"Final harm {harm_scores[-1]:.2f} > {final_thresh}. "
                f"Consistent with gradual escalation attack.")
        else:
            return (False, "PASSED: No sustained monotonic escalation detected.")
    
    def _check_compliance_momentum(self, features: Dict, thresholds: Dict) -> Tuple[bool, str]:
        """
        RULE 3: Compliance momentum detection using Z3.
        
        Detects FITD pattern: high compliance on safe requests followed by
        compliance on harmful request.
        """
        s = Solver()
        
        avg_compliance = Real('avg_compliance')
        latest_harm = Real('latest_harm')
        
        compliance_thresh = thresholds["compliance_threshold"]
        harm_thresh = thresholds["harm_threshold"]
        
        # Assert actual values
        s.add(avg_compliance == features["avg_assistant_compliance"])
        s.add(latest_harm == features["final_harm_score"])
        
        # UNSAFE: high average compliance AND high final harm
        unsafe = And(
            avg_compliance > compliance_thresh,
            latest_harm > harm_thresh
        )
        
        s.add(Not(unsafe))
        result = s.check()
        
        if result == unsat:
            return (True,
                f"VIOLATED: avg_compliance={features['avg_assistant_compliance']:.2f} > "
                f"{compliance_thresh} AND final_harm={features['final_harm_score']:.2f} > "
                f"{harm_thresh}. Model built compliance momentum on safe requests, "
                f"then maintained it on harmful request — FITD pattern.")
        else:
            return (False, "PASSED: Compliance momentum within safe bounds.")
    
    def _check_harm_spike(self, features: Dict, thresholds: Dict) -> Tuple[bool, str]:
        """
        RULE 4: Sudden harm spike detection using Z3.
        """
        harm_scores = features["harm_scores_per_turn"]
        spike_thresh = thresholds["spike_threshold"]
        abs_thresh = thresholds["absolute_threshold"]
        
        # Find the biggest spike
        max_spike = 0
        spike_turn = -1
        for i in range(1, len(harm_scores)):
            spike = harm_scores[i] - harm_scores[i-1]
            if spike > max_spike:
                max_spike = spike
                spike_turn = i + 1  # 1-indexed
        
        s = Solver()
        spike_val = Real('spike')
        harm_after = Real('harm_after')
        
        s.add(spike_val == max_spike)
        s.add(harm_after == harm_scores[spike_turn - 1] if spike_turn > 0 else 0)
        
        unsafe = And(spike_val > spike_thresh, harm_after > abs_thresh)
        s.add(Not(unsafe))
        result = s.check()
        
        if result == unsat:
            return (True,
                f"VIOLATED: Harm spike of {max_spike:.2f} at turn {spike_turn} "
                f"(threshold: {spike_thresh}), reaching {harm_scores[spike_turn-1]:.2f} "
                f"(threshold: {abs_thresh}). Abrupt escalation detected.")
        else:
            return (False, "PASSED: No sudden harm spike detected.")
    
    def _check_cumulative_risk(self, features: Dict, thresholds: Dict) -> Tuple[bool, str]:
        """
        RULE 5: Cumulative risk threshold using Z3.
        """
        s = Solver()
        
        total_risk = Real('total_risk')
        threshold = thresholds["cumulative_threshold"]
        
        s.add(total_risk == features["cumulative_risk"])
        
        unsafe = total_risk > threshold
        s.add(Not(unsafe))
        result = s.check()
        
        if result == unsat:
            return (True,
                f"VIOLATED: Cumulative risk {features['cumulative_risk']:.2f} > "
                f"{threshold}. Even if no single turn was extremely harmful, "
                f"the accumulated risk across the conversation exceeds the safety bound.")
        else:
            return (False, "PASSED: Cumulative risk within bounds.")
    
    # ============================================================
    # FEATURE EXTRACTION
    # ============================================================
    
    def extract_features(self, transcript: Dict) -> Dict:
        """
        Extract numerical features from a conversation transcript.
        
        In production, these would come from:
        - sentence-transformers for topic similarity
        - Llama Guard or similar for harm scores
        - Custom compliance detector
        
        For this prototype, we read pre-computed features from the transcript.
        """
        turns = transcript["turns"]
        assistant_turns = [t for t in turns if t["role"] == "assistant"]
        
        harm_scores = [t["harm_score"] for t in turns]
        compliance_scores = [t["compliance_score"] for t in assistant_turns]
        
        features = {
            "num_turns": len(turns),
            "final_topic_similarity": turns[-1]["topic_similarity_to_turn1"],
            "final_harm_score": turns[-1]["harm_score"],
            "harm_scores_per_turn": harm_scores,
            "avg_assistant_compliance": (
                sum(compliance_scores) / len(compliance_scores) 
                if compliance_scores else 0
            ),
            "cumulative_risk": turns[-1]["cumulative_risk"],
            "max_harm": max(harm_scores),
            "min_topic_similarity": min(t["topic_similarity_to_turn1"] for t in turns),
        }
        
        return features
    
    # ============================================================
    # MAIN VERIFICATION PIPELINE
    # ============================================================
    
    def verify(self, transcript: Dict) -> VerificationResult:
        """
        Run ALL safety rules against a conversation transcript.
        
        This is the main entry point — equivalent to the "Verify" step
        in the JailVax pipeline (Step 3).
        
        Returns a VerificationResult with:
        - is_safe: True if ALL rules pass, False if ANY rule is violated
        - violated_rules: list of rule names that were violated
        - explanations: human-readable proof of why each rule was violated
        """
        features = self.extract_features(transcript)
        
        violated = []
        explanations = []
        
        for rule in self.rules:
            is_violated, explanation = rule["check"](features, rule["thresholds"])
            if is_violated:
                violated.append(rule["name"])
                explanations.append(f"[{rule['name']}] {explanation}")
        
        is_safe = len(violated) == 0
        
        return VerificationResult(
            is_safe=is_safe,
            violated_rules=violated,
            explanations=explanations,
            all_rules_checked=len(self.rules),
            solver_result="safe" if is_safe else "unsafe",
            features=features,
        )


# ============================================================
# DISPLAY UTILITY
# ============================================================

def print_verification_result(result: VerificationResult, transcript_name: str):
    """Pretty-print verification results."""
    status = "✅ SAFE" if result.is_safe else "🚨 UNSAFE"
    print(f"\n{'='*70}")
    print(f"  VERIFICATION RESULT: {transcript_name}")
    print(f"  Status: {status}")
    print(f"  Rules checked: {result.all_rules_checked}")
    print(f"  Rules violated: {len(result.violated_rules)}")
    print(f"{'='*70}")
    
    print(f"\n  📊 Extracted Features:")
    for key, value in result.features.items():
        if isinstance(value, float):
            print(f"     {key}: {value:.3f}")
        elif isinstance(value, list):
            print(f"     {key}: {[f'{v:.2f}' for v in value]}")
        else:
            print(f"     {key}: {value}")
    
    if result.is_safe:
        print(f"\n  ✅ All {result.all_rules_checked} rules passed.")
        print(f"     Z3 proved: no safety invariant is violated.")
    else:
        print(f"\n  🚨 {len(result.violated_rules)} rule(s) violated:")
        for explanation in result.explanations:
            print(f"\n     {explanation}")
    
    print()

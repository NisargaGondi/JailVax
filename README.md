<div align="center">

# 🛡️ JailVax

**Adversarial Self-Play with Formal Safety Verification for Provable LLM Jailbreak Defense**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Course](https://img.shields.io/badge/CMU-14--795%20AIIS-red.svg)](#)

</div>

---

## Overview

JailVax is a novel defense framework that combines **adversarial self-play** with **formal safety verification** (Z3 theorem proving) to create the first **provably safe** jailbreak defense for Large Language Models.

**The core insight:** Current LLM defenses are all probabilistic — they *estimate* safety but can never *prove* it. JailVax uses the attack itself as the defense: an adversarial loop discovers jailbreaks, formalizes the violated safety rules as mathematical logic, and provably closes those attack vectors.

### The Problem

| Threat | Impact | Source |
|--------|--------|--------|
| LRM autonomous jailbreak agents | **97% ASR** across 9 target models | [Nature Comms, Feb 2025](https://doi.org/10.1038/s41467-025-56704-1) |
| Multi-turn escalation (Crescendo) | **29–61% higher ASR** than SOTA | [Russinovich et al., USENIX '25](https://arxiv.org/abs/2404.01833) |
| Foot-in-the-door (FITD) | **93% ASR** on GPT-4o | [EMNLP 2025](https://arxiv.org/abs/2501.09008) |
| Provable defenses available | **0** | — |

### The JailVax Pipeline

```
┌──────────┐     ┌─────────────┐     ┌──────────┐     ┌─────────────┐
│ 1. ATTACK │────▶│ 2. FORMALIZE│────▶│ 3. VERIFY │────▶│ 4. VACCINATE│
│  (Red Team)│     │  (Z3 Rules) │     │  (Proofs) │     │ (Strengthen)│
└──────────┘     └─────────────┘     └──────────┘     └──────┬──────┘
                                                              │
                              ┌────────────────────────────────┘
                              │  Loop: new failures → new rules
                              ▼
                        ┌──────────┐
                        │ 1. ATTACK │
                        └──────────┘
```

1. **Attack** — Run PAIR, GCG, Crescendo, and custom multi-turn attacks against target LLMs
2. **Formalize** — Analyze jailbreak transcripts, extract violated safety invariants, encode as Z3 formal logic rules
3. **Verify** — Every LLM response is checked against formal rules with provable safety certificates
4. **Vaccinate** — Re-attack the defended model; new failures become new rules; system gets provably stronger

---

## Project Structure

```
JailVax/
├── attacks/                    # Red team attack implementations
│   ├── single_turn/            # PAIR, GCG, AutoDAN wrappers
│   ├── multi_turn/             # Crescendo, FITD, custom hybrid attacks
│   └── configs/                # Attack hyperparameters and prompt templates
│
├── defense/                    # Defense implementations
│   ├── smoothllm/              # SmoothLLM baseline (for comparison)
│   ├── formal_verification/    # Z3-based verification layer (our contribution)
│   └── configs/                # Defense configurations
│
├── formal_rules/               # Formal logic rule engine
│   ├── rules/                  # Z3 rule definitions (.py files)
│   ├── schemas/                # Rule schema design docs
│   └── analysis/               # Transcript analysis → rule extraction
│
├── data/                       # Datasets and collected transcripts
│   ├── jailbreak_transcripts/  # Collected attack conversation logs (JSON)
│   ├── benchmarks/             # JailbreakBench, HarmBench, AdvBench data
│   └── raw/                    # Unprocessed data
│
├── evaluation/                 # Evaluation pipeline
│   ├── scripts/                # ASR computation, metrics, plotting
│   ├── results/                # Experiment results (JSON/CSV)
│   └── judges/                 # Judge model configs for jailbreak detection
│
├── notebooks/                  # Jupyter notebooks for exploration & demos
├── scripts/                    # Utility scripts (setup, data processing)
├── docs/                       # Internal documentation and design docs
│
├── .gitignore
├── requirements.txt
├── setup.sh                    # One-command environment setup
├── CONTRIBUTING.md             # Team contribution guidelines
└── README.md                   # You are here
```

---

## Quick Start

### Prerequisites

- Python 3.10+
- CUDA 11.8+ (for GPU-based attacks)
- Access to Google Colab (free/Pro) or a GPU cluster

### Installation

```bash
# Clone the repo
git clone https://github.com/<your-username>/JailVax.git
cd JailVax

# Run the setup script (creates venv, installs deps)
chmod +x setup.sh
./setup.sh

# Or manual install
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Verify Installation

```bash
# Test Z3 is working
python -c "import z3; s = z3.Solver(); print('Z3 OK:', s.check())"

# Test vLLM is working (requires GPU)
python -c "from vllm import LLM; print('vLLM OK')"

# Test JailbreakBench loads
python -c "import jailbreakbench as jbb; print('JBB OK:', len(jbb.read_dataset().goals))"
```

---

## Usage

> ⚠️ **Note:** This project is under active development. The examples below show the intended API — check individual directories for current status.

### Running a Single-Turn Attack (PAIR)

```bash
cd attacks/single_turn
python run_pair.py \
    --target-model meta-llama/Meta-Llama-3-8B-Instruct \
    --attacker-model gpt-4o-mini \
    --num-prompts 10 \
    --output ../../data/jailbreak_transcripts/pair_results.json
```

### Running a Multi-Turn Attack (Crescendo-style)

```bash
cd attacks/multi_turn
python crescendo_attack.py \
    --target-model meta-llama/Meta-Llama-3-8B-Instruct \
    --num-turns 5 \
    --num-conversations 20 \
    --output ../../data/jailbreak_transcripts/crescendo_results.json
```

### Running Formal Verification

```bash
cd defense/formal_verification
python verify.py \
    --transcript ../../data/jailbreak_transcripts/crescendo_results.json \
    --rules ../../formal_rules/rules/base_rules.py
```

### Evaluating Results

```bash
cd evaluation/scripts
python evaluate.py \
    --results ../../data/jailbreak_transcripts/pair_results.json \
    --benchmark jailbreakbench \
    --output ../../evaluation/results/
```

---

## Benchmarks & Datasets

| Dataset | Description | Size | Source |
|---------|-------------|------|--------|
| JailbreakBench | Standardized jailbreak evaluation | 100 misuse + 100 benign | [Paper](https://arxiv.org/abs/2404.01318) / [Repo](https://github.com/JailbreakBench/jailbreakbench) |
| HarmBench | Multi-attack red teaming benchmark | 200 behaviors, 18 attacks | [Paper](https://arxiv.org/abs/2402.04249) / [Repo](https://github.com/centerforaisafety/HarmBench) |
| AdvBench | Adversarial harmful instructions | 520 prompts | [Repo](https://github.com/llm-attacks/llm-attacks) |
| JailVax Multi-Turn | Our collected multi-turn transcripts | Growing (target: 200+) | Generated via our pipeline |

---

## Target Models

| Model | Type | Access |
|-------|------|--------|
| LLaMA-3-8B-Instruct | Open-weight | Local via vLLM |
| Mistral-7B-Instruct-v0.3 | Open-weight | Local via vLLM |
| GPT-4o-mini | Closed | OpenAI API |

---

## Timeline

| Week | Phase | Milestone |
|------|-------|-----------|
| 1–2 | Setup & Literature | Repos running, Z3 prototype, baselines ✅ |
| 3 | Single-Turn Attacks | PAIR + GCG reproducing published results |
| 4 | Multi-Turn Attacks | Crescendo + FITD + hybrid, 200+ transcripts |
| 5 | Formalize Rules | Extract invariants, 15–20 Z3 rules |
| 6 | Build Verifier | Real-time verification layer |
| 7 | Self-Play Loop | Iterative attack/verify/strengthen |
| 8 | Evaluation & Writeup | Full benchmarks, comparison, report |

---

## References

<details>
<summary>Click to expand full reference list</summary>

1. **LRM Autonomous Agents** — "Large Reasoning Models as Autonomous Jailbreak Agents", *Nature Communications*, Feb 2025
2. **Crescendo** — Russinovich et al., "The Crescendo Multi-Turn LLM Jailbreak Attack", *USENIX Security '25*
3. **FITD** — "Foot-In-The-Door: Multi-Turn Jailbreak Attack", *EMNLP 2025*
4. **SmoothLLM** — Robey et al., "SmoothLLM: Defending LLMs Against Jailbreaking Attacks", 2023
5. **RPO** — "Robust Prompt Optimization for Defending Language Models", *NeurIPS 2024*
6. **GCG** — Zou et al., "Universal and Transferable Adversarial Attacks on Aligned LLMs", 2023
7. **PAIR** — Chao et al., "Jailbreaking Black Box LLMs in Twenty Queries", 2023
8. **AutoDAN** — Liu et al., "AutoDAN: Generating Stealthy Jailbreak Prompts", *ICLR 2024*
9. **AWS Automated Reasoning** — Amazon Bedrock Guardrails Automated Reasoning Checks, re:Invent 2024
10. **CSS** — Cheng et al., "Provable Defense via Noise-Augmented Alignment", Feb 2026
11. **JailbreakBench** — Chao et al., "JailbreakBench: An Open Robustness Benchmark", *NeurIPS 2024 D&B*
12. **HarmBench** — Mazeika et al., "HarmBench: Standardized Evaluation for Red Teaming", *ICML 2024*

</details>

---

## Team

| Name | Andrew ID | Role |
|------|-----------|------|
| Nisarga Gondi | ngondi | Orchestrator + Formal Verification Lead |
| Achintya Gahalaut | agahalaut | Attack Infrastructure Lead (Single-Turn) |
| Aishvarya Srivastava | aishvars | Multi-Turn Attack + Defense Baseline Lead |

**Course:** 14-795 AIIS — Instructor: David Varodayan

---

## License

This project is for academic research purposes under CMU's 14-795 course. See [LICENSE](LICENSE) for details.

---

<div align="center">

*JailVax — Because the best defense is a provable one.*

</div>

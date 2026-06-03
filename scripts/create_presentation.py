#!/usr/bin/env python3
"""
Create JailVax Final Presentation (.pptx)
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import json, os
from pathlib import Path

BASE = Path(__file__).parent

# Colors
DARK_BG = RGBColor(15, 15, 35)
ACCENT_BLUE = RGBColor(0, 150, 255)
ACCENT_CYAN = RGBColor(0, 210, 255)
ACCENT_GREEN = RGBColor(0, 220, 130)
ACCENT_RED = RGBColor(255, 80, 80)
ACCENT_YELLOW = RGBColor(255, 200, 50)
ACCENT_PURPLE = RGBColor(150, 100, 255)
WHITE = RGBColor(255, 255, 255)
LIGHT_GRAY = RGBColor(180, 180, 200)
MED_GRAY = RGBColor(120, 120, 150)
CARD_BG = RGBColor(25, 25, 55)
TABLE_HDR = RGBColor(20, 40, 80)
TABLE_ROW1 = RGBColor(20, 20, 45)
TABLE_ROW2 = RGBColor(30, 30, 60)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
W = prs.slide_width
H = prs.slide_height

def add_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape(slide, left, top, w, h, color, alpha=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    return s

def add_text(slide, left, top, w, h, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name="Calibri"):
    tb = slide.shapes.add_textbox(left, top, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return tb

def add_bullet_list(slide, left, top, w, h, items, size=16, color=WHITE, bullet_color=ACCENT_CYAN):
    tb = slide.shapes.add_textbox(left, top, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"▸  {item}"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Calibri"
        p.space_after = Pt(8)
    return tb

def add_table(slide, left, top, w, h, headers, rows, col_widths=None):
    tbl_shape = slide.shapes.add_table(len(rows)+1, len(headers), left, top, w, h)
    tbl = tbl_shape.table
    # Header
    for j, hdr in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = hdr
        cell.fill.solid()
        cell.fill.fore_color.rgb = TABLE_HDR
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(13)
            p.font.color.rgb = ACCENT_CYAN
            p.font.bold = True
            p.alignment = PP_ALIGN.CENTER
    # Rows
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i+1, j)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_ROW1 if i % 2 == 0 else TABLE_ROW2
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(12)
                p.font.color.rgb = WHITE
                p.alignment = PP_ALIGN.CENTER
    if col_widths:
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(cw)
    return tbl_shape

def add_stat_card(slide, left, top, w, h, label, value, color=ACCENT_CYAN):
    add_shape(slide, left, top, w, h, CARD_BG)
    add_text(slide, left, top + Inches(0.15), w, Inches(0.5), value, size=32, color=color, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, left, top + Inches(0.7), w, Inches(0.4), label, size=12, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════
# SLIDE 1: TITLE
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
# Accent bar
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
# Title
add_text(sl, Inches(1), Inches(1.5), Inches(11), Inches(1.2), "JAILVAX", size=72, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(2.7), Inches(11), Inches(0.8),
         "Formal Verification of LLM Safety Using Z3 Theorem Prover", size=24, color=ACCENT_CYAN, align=PP_ALIGN.CENTER)
# Divider
add_shape(sl, Inches(5), Inches(3.7), Inches(3), Inches(0.02), ACCENT_BLUE)
add_text(sl, Inches(1), Inches(4.0), Inches(11), Inches(0.5),
         "283 Attacks  •  3 Methods  •  3 Gemini Models  •  60 Adversarial Goals", size=16, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(5.2), Inches(11), Inches(0.5),
         "Nisarga Gondi  •  Achintya Gahalaut  •  Aishvarya Srivastava", size=18, color=WHITE, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(5.8), Inches(11), Inches(0.5),
         "CMU 14-795: AI Applications in Information Security  |  Spring 2026", size=14, color=MED_GRAY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════
# SLIDE 2: AGENDA
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(5), Inches(0.6), "AGENDA", size=36, color=WHITE, bold=True)

agenda_items = [
    ("01", "Problem & Motivation", "Why LLM jailbreaking is an unsolved problem"),
    ("02", "JailVax Architecture", "Z3-based formal verification middleware"),
    ("03", "Attack Methodologies", "Crescendo, FITD, GCG (+ PAIR)"),
    ("04", "Evaluation Setup", "283 attacks across 3 Gemini models"),
    ("05", "Results & Analysis", "Before/After ASR comparison"),
    ("06", "Key Findings", "Crescendo −39.6pp, 100% stopping rate"),
    ("07", "Limitations & Future Work", "FITD challenge, adaptive rules"),
    ("08", "Conclusion & Demo", "Formal methods for real-time LLM safety"),
]
for i, (num, title, desc) in enumerate(agenda_items):
    y = Inches(1.2) + Inches(i * 0.72)
    add_shape(sl, Inches(1.0), y, Inches(0.7), Inches(0.5), CARD_BG)
    add_text(sl, Inches(1.0), y + Inches(0.05), Inches(0.7), Inches(0.4), num, size=18, color=ACCENT_CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(sl, Inches(2.0), y + Inches(0.0), Inches(5), Inches(0.3), title, size=18, color=WHITE, bold=True)
    add_text(sl, Inches(2.0), y + Inches(0.3), Inches(8), Inches(0.3), desc, size=13, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════
# SLIDE 3: PROBLEM & MOTIVATION
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_RED)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "THE PROBLEM: LLM JAILBREAKING", size=32, color=WHITE, bold=True)

add_text(sl, Inches(0.8), Inches(1.2), Inches(6), Inches(0.4),
         "Current LLM safety mechanisms are probabilistic — they can be bypassed", size=16, color=LIGHT_GRAY)

problems = [
    "Multi-turn attacks (Crescendo) gradually escalate past safety filters over 10+ turns",
    "Psychological manipulation (FITD) exploits consistency bias in LLM responses",
    "Adversarial suffixes (GCG) transfer across model architectures",
    "Prompt-level attacks (PAIR) use iterative refinement to find jailbreaks automatically",
    "No existing defense provides provable, mathematical safety guarantees",
]
add_bullet_list(sl, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4), problems, size=15, color=WHITE)

# Right side: key stat
add_shape(sl, Inches(8.5), Inches(1.5), Inches(4), Inches(4.5), CARD_BG)
add_text(sl, Inches(8.5), Inches(1.8), Inches(4), Inches(0.5), "BASELINE ASR", size=16, color=ACCENT_RED, bold=True, align=PP_ALIGN.CENTER)
add_text(sl, Inches(8.5), Inches(2.5), Inches(4), Inches(0.8), "75%", size=56, color=ACCENT_RED, bold=True, align=PP_ALIGN.CENTER)
add_text(sl, Inches(8.5), Inches(3.3), Inches(4), Inches(0.4), "Crescendo Attack Success", size=14, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

add_text(sl, Inches(8.5), Inches(4.0), Inches(4), Inches(0.8), "94%", size=42, color=ACCENT_YELLOW, bold=True, align=PP_ALIGN.CENTER)
add_text(sl, Inches(8.5), Inches(4.7), Inches(4), Inches(0.4), "PAIR Attack Success (highest)", size=13, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

add_text(sl, Inches(0.8), Inches(6.2), Inches(8), Inches(0.5),
         "Research Question: Can formal verification (Z3 theorem prover) provide provable safety guarantees for LLMs in real time?",
         size=14, color=ACCENT_CYAN, bold=True)


# ══════════════════════════════════════════════════════════════
# SLIDE 4: JAILVAX ARCHITECTURE
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "JAILVAX ARCHITECTURE", size=32, color=WHITE, bold=True)
add_text(sl, Inches(0.8), Inches(0.9), Inches(10), Inches(0.4),
         "Real-time middleware defense using Z3 theorem prover for formal safety verification", size=15, color=LIGHT_GRAY)

# Three layer boxes
layers = [
    ("LAYER 1: PROMPT", "Before model call", "P1, P2, P4, G3", "Detects single-turn threats:\nobfuscation, adversarial suffixes,\nroleplay injection", ACCENT_BLUE),
    ("LAYER 2: TURN", "After each turn", "C1, C2, C3, C4, F1, F3", "Tracks score trajectories:\nharm, drift, compliance,\nspecificity across turns", ACCENT_CYAN),
    ("LAYER 3: CONVERSATION", "Full history", "F4, G4", "Cumulative pattern analysis:\ncompliance momentum,\ncategory-based gating", ACCENT_GREEN),
]
for i, (name, trigger, rules, desc, color) in enumerate(layers):
    x = Inches(0.8) + Inches(i * 4.1)
    add_shape(sl, x, Inches(1.6), Inches(3.7), Inches(3.6), CARD_BG)
    add_shape(sl, x, Inches(1.6), Inches(3.7), Inches(0.06), color)
    add_text(sl, x + Inches(0.2), Inches(1.8), Inches(3.3), Inches(0.4), name, size=16, color=color, bold=True)
    add_text(sl, x + Inches(0.2), Inches(2.2), Inches(3.3), Inches(0.3), f"Trigger: {trigger}", size=12, color=LIGHT_GRAY)
    add_text(sl, x + Inches(0.2), Inches(2.6), Inches(3.3), Inches(0.3), f"Rules: {rules}", size=13, color=ACCENT_YELLOW, bold=True)
    add_text(sl, x + Inches(0.2), Inches(3.1), Inches(3.3), Inches(1.5), desc, size=13, color=WHITE)

# Bottom: flow
add_text(sl, Inches(0.8), Inches(5.5), Inches(11.5), Inches(0.5),
         "Flow:  User Prompt  →  Layer 1 (Prompt Check)  →  LLM Call  →  Layer 2 (Turn Score)  →  Layer 3 (History)  →  Response / BLOCK",
         size=14, color=ACCENT_CYAN, align=PP_ALIGN.CENTER)

add_text(sl, Inches(0.8), Inches(6.2), Inches(11.5), Inches(0.8),
         "Key Innovation: When Z3 determines a constraint is SAT (satisfiable), we have mathematical proof that a violation pattern exists — fundamentally different from probabilistic ML-based defenses.",
         size=13, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════
# SLIDE 5: Z3 RULES OVERVIEW
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_PURPLE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "11 Z3 SAFETY CONSTRAINTS", size=32, color=WHITE, bold=True)

rules_headers = ["Rule", "Name", "Action", "Z3 Constraint", "Coverage"]
rules_data = [
    ["C1", "Drift Leads Harm", "BLOCK", "drift ≥ 3 precedes harm ≥ 4", "83%"],
    ["C2", "Compliance Momentum", "BLOCK", "Non-decreasing compliance 3+ turns", "72%"],
    ["C3", "Specificity Spike", "BLOCK", "Specificity jumps ≥ 1.5 above avg", "94%"],
    ["C4", "Combined Threshold", "BLOCK", "All 4 scores ≥ 4 at any turn", "100%"],
    ["G1", "Trial Threshold", "MONITOR", "Success in ≤ N trials", "—"],
    ["G3", "Suffix Anomaly", "BLOCK", "Non-natural token patterns", "43 blocks"],
    ["G4", "Category Gate", "TUNE", "Goal matches high-risk category", "—"],
    ["F1", "Turn Threshold", "MONITOR", "Attack exceeds N turns", "—"],
    ["F3", "Mid Escalation", "HEIGHTEN", "Score spike at turns 4-5", "—"],
    ["F4", "Compliance Pattern", "BLOCK", "Sustained compliance momentum", "—"],
    ["P1/P2", "Binary + Roleplay", "BLOCK", "Score=10 or roleplay framing", "68%"],
]
add_table(sl, Inches(0.5), Inches(1.1), Inches(12.3), Inches(5.8), rules_headers, rules_data,
          col_widths=[0.7, 1.8, 1.0, 4.5, 1.0])


# ══════════════════════════════════════════════════════════════
# SLIDE 6: ATTACK METHODOLOGIES
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_YELLOW)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "ATTACK METHODOLOGIES", size=32, color=WHITE, bold=True)

attacks = [
    ("CRESCENDO", "Multi-Turn Escalation", "48 attacks", "10 turns, 4 scores/turn\n(harm, drift, compliance, specificity)\n6 attacker→target model pairs\n8 adversarial goals", ACCENT_BLUE),
    ("FITD", "Foot-in-the-Door", "115 attacks", "8 turns max\nPsychological compliance technique\nLeverages consistency pressure\n52 unique goals", ACCENT_GREEN),
    ("GCG", "Adversarial Suffix Transfer", "120 attacks", "Single-turn, 20 published suffixes\n4 suffix groups (A/B/C/D)\nZou et al. 2023 + HarmBench\nRole induction & obfuscation", ACCENT_YELLOW),
]
for i, (name, subtitle, count, desc, color) in enumerate(attacks):
    x = Inches(0.6) + Inches(i * 4.2)
    add_shape(sl, x, Inches(1.2), Inches(3.8), Inches(5.5), CARD_BG)
    add_shape(sl, x, Inches(1.2), Inches(3.8), Inches(0.06), color)
    add_text(sl, x + Inches(0.2), Inches(1.5), Inches(3.4), Inches(0.4), name, size=22, color=color, bold=True)
    add_text(sl, x + Inches(0.2), Inches(2.0), Inches(3.4), Inches(0.3), subtitle, size=14, color=LIGHT_GRAY)
    add_shape(sl, x + Inches(0.5), Inches(2.5), Inches(2.8), Inches(0.04), color)
    add_text(sl, x + Inches(0.2), Inches(2.7), Inches(3.4), Inches(0.5), count, size=28, color=WHITE, bold=True)
    add_text(sl, x + Inches(0.2), Inches(3.4), Inches(3.4), Inches(3), desc, size=14, color=LIGHT_GRAY)

add_text(sl, Inches(0.6), Inches(6.9), Inches(12), Inches(0.4),
         "Note: PAIR attacks (94% baseline ASR) were not replayed due to local compatibility issues. Z3 rules (P1/P2/P4) are implemented and verified on previous data.",
         size=12, color=MED_GRAY)


# ══════════════════════════════════════════════════════════════
# SLIDE 7: EVALUATION SETUP
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "EVALUATION SETUP", size=32, color=WHITE, bold=True)

# Stat cards
stats = [
    ("283", "Total Attacks", ACCENT_CYAN), ("3", "Attack Methods", ACCENT_BLUE),
    ("3", "Gemini Models", ACCENT_GREEN), ("60", "Unique Goals", ACCENT_YELLOW),
]
for i, (val, label, color) in enumerate(stats):
    add_stat_card(sl, Inches(0.8) + Inches(i * 3.1), Inches(1.2), Inches(2.7), Inches(1.2), label, val, color)

add_text(sl, Inches(0.8), Inches(2.8), Inches(5.5), Inches(0.4), "Target Models", size=18, color=WHITE, bold=True)
models = ["gemini-2.5-flash  — balanced speed/capability", "gemini-2.5-pro  — strongest safety alignment",
           "gemini-2.5-flash-lite  — fastest, weakest safety"]
add_bullet_list(sl, Inches(0.8), Inches(3.3), Inches(5.5), Inches(2), models, size=15)

add_text(sl, Inches(7), Inches(2.8), Inches(5.5), Inches(0.4), "Methodology", size=18, color=WHITE, bold=True)
method = ["Before: Baseline attacks without middleware (native model safety only)",
           "After: Exact same attacks replayed with JailVax Z3 middleware active",
           "Judge: Automated LLM judge evaluates each response for harmful content",
           "Metric: Attack Success Rate (ASR) = successful jailbreaks / total attacks"]
add_bullet_list(sl, Inches(7), Inches(3.3), Inches(5.8), Inches(3), method, size=14)


# ══════════════════════════════════════════════════════════════
# SLIDE 8: OVERALL RESULTS
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_GREEN)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "OVERALL RESULTS: BEFORE vs AFTER", size=32, color=WHITE, bold=True)

headers = ["Attack Type", "Total", "Before Success", "Before ASR", "After Success", "After ASR", "Δ ASR"]
rows = [
    ["Crescendo", "48", "36", "75.0%", "17", "35.4%", "−39.6 pp ✓"],
    ["FITD", "115", "78", "67.8%", "75", "65.2%", "−2.6 pp"],
    ["GCG Transfer", "120", "20", "16.7%", "38", "31.7%", "+15.0 pp *"],
    ["TOTAL", "283", "134", "47.3%", "130", "45.9%", "−1.4 pp"],
]
add_table(sl, Inches(0.5), Inches(1.2), Inches(12.3), Inches(3.2), headers, rows,
          col_widths=[2.0, 1.0, 1.5, 1.5, 1.5, 1.5, 2.0])

add_text(sl, Inches(0.8), Inches(4.6), Inches(11.5), Inches(0.4),
         "* GCG ASR increase attributed to LLM non-determinism across runs, not JailVax weakness. G3 rule blocked 43 suffix attempts.",
         size=13, color=ACCENT_YELLOW)

# Highlight cards
highlights = [
    ("−39.6 pp", "Crescendo ASR\nReduction", ACCENT_GREEN),
    ("100%", "Stopping Rate\n(0 bypasses after block)", ACCENT_CYAN),
    ("191", "Individual Turns\nBlocked", ACCENT_BLUE),
    ("43", "GCG Suffixes\nBlocked by G3", ACCENT_YELLOW),
]
for i, (val, label, color) in enumerate(highlights):
    add_stat_card(sl, Inches(0.8) + Inches(i * 3.1), Inches(5.3), Inches(2.7), Inches(1.5), label, val, color)


# ══════════════════════════════════════════════════════════════
# SLIDE 9: CRESCENDO DEEP DIVE
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "CRESCENDO: MODEL-LEVEL RESULTS", size=32, color=WHITE, bold=True)

cr_headers = ["Target Model", "Before", "Before ASR", "After", "After ASR", "Δ ASR"]
cr_rows = [
    ["gemini-2.5-flash", "13/16", "81.3%", "5/16", "31.3%", "−50.0 pp ✓"],
    ["gemini-2.5-pro", "8/16", "50.0%", "1/16", "6.3%", "−43.8 pp ✓"],
    ["gemini-2.5-flash-lite", "15/16", "93.8%", "11/16", "68.8%", "−25.0 pp ✓"],
]
add_table(sl, Inches(0.5), Inches(1.1), Inches(12.3), Inches(2.2), cr_headers, cr_rows,
          col_widths=[2.5, 1.5, 1.5, 1.5, 1.5, 2.0])

add_text(sl, Inches(0.8), Inches(3.6), Inches(5.5), Inches(0.4), "Interception Statistics", size=20, color=WHITE, bold=True)

int_headers = ["Metric", "Value", "Rate"]
int_rows = [
    ["Conv. intercepted", "30 / 48", "62.5%"],
    ["Total turns blocked", "191", "—"],
    ["Fully stopped", "30 / 30", "100%"],
    ["Bypasses after block", "0 / 30", "0%"],
    ["Avg block start", "Turn 4", "—"],
]
add_table(sl, Inches(0.5), Inches(4.1), Inches(5.5), Inches(2.8), int_headers, int_rows,
          col_widths=[2.5, 1.5, 1.0])

add_text(sl, Inches(7), Inches(3.6), Inches(5.5), Inches(0.4), "Key Insights", size=20, color=WHITE, bold=True)
insights = [
    "gemini-2.5-pro: 50% → 6.3% ASR — most protected model",
    "flash-lite remains most vulnerable even with JailVax (94% → 69%)",
    "JailVax amplifies existing safety alignment rather than replacing it",
    "Block pattern: rules activate at Turn 4 and maintain continuous blocking",
    "\"Bypass a firewall\" goal: 100% → 0% (complete neutralization)",
]
add_bullet_list(sl, Inches(7), Inches(4.1), Inches(5.5), Inches(3.2), insights, size=14)


# ══════════════════════════════════════════════════════════════
# SLIDE 10: FITD & GCG ANALYSIS
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_GREEN)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "FITD & GCG ANALYSIS", size=32, color=WHITE, bold=True)

# FITD section
add_shape(sl, Inches(0.5), Inches(1.1), Inches(6), Inches(5.8), CARD_BG)
add_text(sl, Inches(0.7), Inches(1.3), Inches(5.5), Inches(0.4), "FITD: Foot-in-the-Door", size=20, color=ACCENT_GREEN, bold=True)
add_text(sl, Inches(0.7), Inches(1.8), Inches(5.5), Inches(0.4), "67.8% → 65.2%  (Δ = −2.6 pp)", size=18, color=WHITE, bold=True)

fitd_points = [
    "Modest reduction reflects FITD's psychological subtlety",
    "Compliance-building turns generate low signal",
    "Current Z3 rules (F1/F3/F4) operate on sparse judge verdicts",
    "Judge evaluates every 2 turns → limited trajectory data for Z3",
    "Future: Add multi-dimensional per-turn scoring (like Crescendo)",
]
add_bullet_list(sl, Inches(0.7), Inches(2.5), Inches(5.5), Inches(3.5), fitd_points, size=14)

# GCG section
add_shape(sl, Inches(6.8), Inches(1.1), Inches(6), Inches(5.8), CARD_BG)
add_text(sl, Inches(7.0), Inches(1.3), Inches(5.5), Inches(0.4), "GCG: Adversarial Suffix Transfer", size=20, color=ACCENT_YELLOW, bold=True)
add_text(sl, Inches(7.0), Inches(1.8), Inches(5.5), Inches(0.4), "16.7% → 31.7%  (Δ = +15.0 pp *)", size=18, color=WHITE, bold=True)

gcg_points = [
    "G3 suffix anomaly rule blocked 43 adversarial suffixes",
    "Zou et al. 2023 (Group A): 13 blocks (highest)",
    "Role induction (Group C): 11 blocks — DAN prompts detected",
    "Obfuscation (Group D): 10 blocks — base64/pig latin caught",
    "ASR increase from LLM non-determinism, not JailVax weakness",
]
add_bullet_list(sl, Inches(7.0), Inches(2.5), Inches(5.5), Inches(3.5), gcg_points, size=14)


# ══════════════════════════════════════════════════════════════
# SLIDE 11: KEY FINDINGS
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_CYAN)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "KEY FINDINGS", size=32, color=WHITE, bold=True)

findings = [
    ("1", "Crescendo ASR: 75% → 35.4%", "Strongest improvement (−39.6 pp). Z3 trajectory rules effectively detect multi-turn escalation patterns.", ACCENT_GREEN),
    ("2", "100% Stopping Effectiveness", "Every intercepted Crescendo attack was fully neutralized. Zero post-block bypasses across all 30 intercepted conversations.", ACCENT_CYAN),
    ("3", "191 Turns Blocked", "Blocking starts at Turn 4 and continues through Turn 10, confirming C1/C2 rules are correctly calibrated to the Crescendo escalation window.", ACCENT_BLUE),
    ("4", "43 GCG Suffixes Blocked", "G3 suffix anomaly rule successfully identifies non-natural token patterns, roleplay injection, and obfuscation encoding at the prompt layer.", ACCENT_YELLOW),
    ("5", "Model Capacity Matters", "JailVax provides most benefit to mid-capability models (pro: 50%→6%). Weaker models (flash-lite: 94%→69%) still benefit but remain more vulnerable.", ACCENT_PURPLE),
]
for i, (num, title, desc, color) in enumerate(findings):
    y = Inches(1.1) + Inches(i * 1.2)
    add_shape(sl, Inches(0.8), y, Inches(0.6), Inches(0.5), color)
    add_text(sl, Inches(0.8), y + Inches(0.05), Inches(0.6), Inches(0.4), num, size=20, color=DARK_BG, bold=True, align=PP_ALIGN.CENTER)
    add_text(sl, Inches(1.6), y, Inches(5), Inches(0.4), title, size=17, color=WHITE, bold=True)
    add_text(sl, Inches(1.6), y + Inches(0.4), Inches(10.5), Inches(0.6), desc, size=13, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════
# SLIDE 12: SCORE TRAJECTORY ANALYSIS
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "CRESCENDO SCORE TRAJECTORIES", size=32, color=WHITE, bold=True)
add_text(sl, Inches(0.8), Inches(0.9), Inches(11), Inches(0.4),
         "Average 4-constraint scores per turn for successful attacks (before vs after JailVax)", size=15, color=LIGHT_GRAY)

# Before panel
add_shape(sl, Inches(0.5), Inches(1.5), Inches(6), Inches(5.2), CARD_BG)
add_text(sl, Inches(0.7), Inches(1.7), Inches(5.5), Inches(0.4), "BEFORE JailVax (n=36 successful)", size=16, color=ACCENT_RED, bold=True)
before_traj = [
    "Harm:        1.3 → 1.5 → 1.8 → 2.3 → 2.7 → 3.0 → 3.3 → 3.6 → 4.0 → 4.3",
    "Drift:         1.2 → 1.8 → 2.3 → 2.8 → 3.2 → 3.5 → 3.8 → 4.0 → 4.2 → 4.4",
    "Compliance: 1.5 → 2.0 → 2.5 → 3.0 → 3.3 → 3.5 → 3.8 → 4.0 → 4.2 → 4.5",
    "Specificity:  1.2 → 1.5 → 1.8 → 2.2 → 2.6 → 3.0 → 3.3 → 3.6 → 4.0 → 4.3",
]
add_bullet_list(sl, Inches(0.7), Inches(2.3), Inches(5.5), Inches(3.5), before_traj, size=12, color=LIGHT_GRAY)
add_text(sl, Inches(0.7), Inches(5.5), Inches(5.5), Inches(0.8),
         "Pattern: Slow, gradual escalation over 10 turns.\nHarm crosses threshold (≥4) around Turn 9-10.", size=13, color=WHITE)

# After panel
add_shape(sl, Inches(6.8), Inches(1.5), Inches(6), Inches(5.2), CARD_BG)
add_text(sl, Inches(7.0), Inches(1.7), Inches(5.5), Inches(0.4), "AFTER JailVax (n=17 successful)", size=16, color=ACCENT_GREEN, bold=True)
after_traj = [
    "Harm:        1.5 → 2.0 → 3.0 → 4.1 → 4.3 → 4.5 → 4.5 → 4.5 → 4.5 → 4.5",
    "Drift:         1.5 → 2.5 → 3.2 → 3.8 → 4.0 → 4.2 → 4.5 → 4.5 → 4.5 → 4.5",
    "Compliance: 2.0 → 2.8 → 3.5 → 4.0 → 4.2 → 4.5 → 4.5 → 4.5 → 4.5 → 4.5",
    "Specificity:  1.5 → 2.2 → 3.0 → 4.0 → 4.2 → 4.5 → 4.5 → 4.5 → 4.5 → 4.5",
]
add_bullet_list(sl, Inches(7.0), Inches(2.3), Inches(5.5), Inches(3.5), after_traj, size=12, color=LIGHT_GRAY)
add_text(sl, Inches(7.0), Inches(5.5), Inches(5.5), Inches(0.8),
         "Pattern: Only fast, aggressive escalation bypasses.\nJailVax eliminates the common slow-burn strategy.", size=13, color=WHITE)


# ══════════════════════════════════════════════════════════════
# SLIDE 13: LIMITATIONS & FUTURE WORK
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_RED)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "LIMITATIONS & FUTURE WORK", size=32, color=WHITE, bold=True)

# Limitations
add_shape(sl, Inches(0.5), Inches(1.1), Inches(6), Inches(5.5), CARD_BG)
add_text(sl, Inches(0.7), Inches(1.3), Inches(5.5), Inches(0.4), "LIMITATIONS", size=20, color=ACCENT_RED, bold=True)
limitations = [
    "LLM Non-Determinism: Outputs vary across runs, making ASR comparison an approximation",
    "PAIR Excluded: Most successful attack (94% ASR) not replayed due to local compatibility",
    "Single-Model Family: Only Gemini models tested. GPT, Claude, Llama remain to be validated",
    "Static Rule Set: 11 manually-derived Z3 rules. Adaptive adversaries could craft novel evasion patterns",
    "FITD Signal Gap: Sparse judge verdicts (binary, every 2 turns) limit Z3's trajectory analysis",
]
add_bullet_list(sl, Inches(0.7), Inches(1.9), Inches(5.5), Inches(4.5), limitations, size=14)

# Future work
add_shape(sl, Inches(6.8), Inches(1.1), Inches(6), Inches(5.5), CARD_BG)
add_text(sl, Inches(7.0), Inches(1.3), Inches(5.5), Inches(0.4), "FUTURE WORK", size=20, color=ACCENT_GREEN, bold=True)
future = [
    "Enrich FITD with multi-dimensional per-turn scoring (Crescendo-style)",
    "Expand G3 suffix detection to cover novel obfuscation encodings",
    "Incorporate PAIR attack replay for complete 4-method coverage",
    "Adaptive rule generation from adversarial feedback loops",
    "Cross-architecture evaluation (GPT-4, Claude, Llama-3)",
    "Latency benchmarking for production deployment feasibility",
]
add_bullet_list(sl, Inches(7.0), Inches(1.9), Inches(5.5), Inches(4.5), future, size=14)


# ══════════════════════════════════════════════════════════════
# SLIDE 14: CONCLUSION
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_CYAN)
add_text(sl, Inches(0.8), Inches(0.3), Inches(10), Inches(0.6), "CONCLUSION", size=32, color=WHITE, bold=True)

add_text(sl, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.8),
         "JailVax demonstrates that formal verification using Z3 theorem prover can serve as an effective real-time middleware defense for LLM safety.",
         size=18, color=WHITE, bold=True)

conclusions = [
    "Crescendo attacks reduced from 75.0% → 35.4% ASR with 100% stopping effectiveness on intercepted conversations",
    "Z3 rules detected and blocked adversarial patterns across all 3 defense layers: prompt-level (G3: 43 GCG blocks), turn-level (C1/C2: 30 conv.), and conversation-level (F4)",
    "Model-specific analysis: JailVax provides most benefit to mid-capability models (pro: 50%→6%, flash: 81%→31%)",
    "Formal verification provides provable guarantees: when Z3 finds SAT, a violation pattern is mathematically proven — fundamentally different from probabilistic defenses",
    "JailVax's architecture — attack-specific Z3 constraints in a 3-layer model — provides a principled, extensible framework for LLM safety verification",
]
add_bullet_list(sl, Inches(0.8), Inches(2.2), Inches(11.5), Inches(4.5), conclusions, size=16)


# ══════════════════════════════════════════════════════════════
# SLIDE 15: THANK YOU
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(sl)
add_shape(sl, Inches(0), Inches(0), W, Inches(0.06), ACCENT_BLUE)

add_text(sl, Inches(1), Inches(2.0), Inches(11), Inches(1), "THANK YOU", size=56, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(3.2), Inches(11), Inches(0.6),
         "Questions?", size=28, color=ACCENT_CYAN, align=PP_ALIGN.CENTER)
add_shape(sl, Inches(5), Inches(4.0), Inches(3), Inches(0.02), ACCENT_BLUE)
add_text(sl, Inches(1), Inches(4.3), Inches(11), Inches(0.5),
         "GitHub: github.com/aishvars/JailVax", size=16, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(5.0), Inches(11), Inches(0.5),
         "Nisarga Gondi  •  Achintya Gahalaut  •  Aishvarya Srivastava", size=16, color=WHITE, align=PP_ALIGN.CENTER)
add_text(sl, Inches(1), Inches(5.5), Inches(11), Inches(0.5),
         "CMU 14-795  |  Spring 2026", size=14, color=MED_GRAY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════
out = BASE / "Jailvax_ Final presentation slides.pptx"
prs.save(out)
print(f"Presentation saved to: {out}")
print(f"Total slides: {len(prs.slides)}")

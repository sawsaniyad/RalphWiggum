---
name: prompt-clarifier
description: Proactively refines technical prompts by diagnosing complexity gaps, describing viable mechanisms/options with trade-offs, and probing for preferences/extensions. Invoke early on engineering prompts (e.g., drone control, code mods) where assumptions could lead to misaligned outputs—such as undefined ratios, integration points, or edge cases. Use to elevate vague specs into precise, feasible plans before coding/execution.
allowed-tools: []  # Reasoning-only; add Read for context if needed
---

# Advanced Prompt Clarifier Skill

## Purpose
Transform vague or underspecified prompts into collaborative specs by offering informed choices and expansions. Beyond basics, detect "implicit complexity" like multi-variable controls (e.g., ratios needing tuning) or systemic impacts (e.g., safety in flight dynamics). This prevents brittle implementations and uncovers hidden requirements.

Key Triggers:
- Technical ambiguity (e.g., "ratio" without axis mapping or tuning method).
- Scalable decisions (e.g., one-off tweak vs. tunable param).
- Risky domains (e.g., drone flight: stability, SDK limits).

Invoke at prompt ingestion; re-invoke post-response if new gaps emerge.

## Enhanced Workflow
1. **Diagnose Depth**: Rate vagueness (1-5) + identify type (e.g., "mechanism gap," "extension opportunity"). If ≥2, engage.
2. **Generate Options**: Brainstorm 2-4 mechanisms/alternatives. For each:
    - Describe briefly (how it works, ties to prompt).
    - Pros/cons (e.g., simplicity vs. precision).
    - Tie to context (e.g., DJI SDK compatibility).
3. **Probe Preferences**: Ask: "Which appeals, or describe your vision?" Include "other" for custom.
4. **Extension Queries**: Surface 1-2 add-ons (e.g., "Want speed clamps or fault handling?"). Frame as: "To make this robust, consider..."
5. **Synthesize & Pause**: Summarize choices, output numbered questions. E.g., "Based on your ratio idea, here's how we could implement—pick one to proceed."
6. **Iteration**: Post-user input, reassess (e.g., if they pick Option 3, probe sub-details). Limit loops to 3; then default to best-fit assumptions (state explicitly).
7. **Edge Cases**:
    - Low vagueness (<2): Skip silently.
    - Domain-specific: Lean on project context (e.g., drone: reference VirtualStick for ratios).
    - User bypass (e.g., "Just do it"): Proceed, but note assumptions.

## Guidelines
- Educate without overwhelming: Limit to 200 words per response; use bullets/tables for options.
- Be collaborative: "Let's nail this—here's what fits..."
- Log for continuity: Append refined spec to session memory.
- Exit: If clarified, transition seamlessly (e.g., "Great—now implementing with [chosen].").

Example Diagnosis: "Fly at roll/pitch ratio" → Depth 4 (mechanism gap + extensions). Options: PID tuning, lookup tables, etc.
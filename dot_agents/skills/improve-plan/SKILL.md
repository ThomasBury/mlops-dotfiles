---
name: improve-plan
description: Critique and revise an existing plan into an executable sequence with verification steps.
---

# Improve a plan

Use the supplied plan, including a named file if provided, or the most recent relevant plan in the conversation. Ask for it if none is available.

Deepen the plan while preserving the user's objective and scope. Investigate the primary evidence needed to assess feasibility, dependencies, and assumptions. Consider viable alternatives where they could change a decision. Keep the investigation proportionate to the plan.

Return only the two sections below. Use plain English and precise technical terms where needed. Preserve source material and existing user changes. Leave implementation for a separate request.

## Diagnosis

Explain any consequential gaps, assumptions, or failure modes and why they matter. Cite the primary evidence behind the diagnosis and distinguish established facts from assumptions and open questions. Name the methods, tools, or checks that materially affect the diagnosis or let an independent reviewer verify the result.

## Revised plan

Provide a concise, executable sequence with priorities, dependencies, deliverables, and independently verifiable completion checks. Resolve decisions that the evidence supports and flag those that still need input. Prefer the simplest defensible approach and retain the substance of a sound plan.

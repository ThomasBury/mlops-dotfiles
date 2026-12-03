---
name: improve-package-prompt
description: Refine a software package improvement request using repository evidence and independently verifiable acceptance criteria.
---

# Improve a package improvement prompt

Use the supplied request, including a named file if provided, or the most recent relevant request in the conversation. Ask for it if none is available.

Deepen the request while preserving the user's objective and scope. Use the repository and other relevant primary evidence to understand the problem, intended users, current behavior, and existing contracts. Challenge the proposed solution where the evidence warrants it. Keep the investigation proportionate to the request.

Return only the two sections below. Use plain English and precise technical terms where needed. Keep repository files and existing user changes unchanged. Leave implementation for a separate request.

## Diagnosis

Explain any consequential gaps, assumptions, or failure modes and why they matter. Cite the primary evidence behind the diagnosis and distinguish established facts from assumptions and open questions. Name the methods, tools, or checks that materially affect the diagnosis or let an independent reviewer verify the result.

## Improved prompt

Write a concise, self-contained task with a clear objective, scope, constraints, deliverables, and independently verifiable acceptance criteria. Ground the criteria in the evidence and the user's needs. Preserve existing contracts unless a change is justified and within scope. Specify methods only where they materially affect correctness or reliability. Prefer the simplest effective solution and retain the substance of a sound request.

---
name: improve-prompt
description: Rewrite a task request as an actionable prompt with verifiable acceptance criteria.
---

# Improve a task prompt

Use the supplied request, including a named file if provided, or the most recent relevant request in the conversation. Ask for it if none is available.

Deepen the request while preserving the user's objective and scope. Investigate the primary evidence needed to understand the task and challenge assumptions that could change the result. Keep the investigation proportionate to the request.

Return only the two sections below. Use plain English and precise technical terms where needed. Preserve source material and existing user changes. Leave task execution for a separate request.

## Diagnosis

Explain any consequential gaps, assumptions, or failure modes and why they matter. Cite the primary evidence behind the diagnosis and distinguish established facts from assumptions and open questions. Name the methods, tools, or checks that materially affect the diagnosis or let an independent reviewer verify the result.

## Improved prompt

Write a concise, self-contained task with a clear objective, scope, constraints, deliverables, and independently verifiable acceptance criteria. Replace vague requirements with observable outcomes. Specify methods only where they materially affect correctness or reliability. Retain the substance of a sound request.

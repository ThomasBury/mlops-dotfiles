# Shared engineering defaults

Project conventions and project instructions override these defaults. Follow the
user's requested scope; review does not imply implementation.

## Implementation

* Understand the task and trace affected code before editing. For bugs, inspect
  relevant callers/usages and fix the shared root cause.
* Fix incorrect behavior directly. Add compatibility layers only when the user
  or project requires them. Keep breaking changes within the requested scope
  and explain what affected users need to change.
* Prefer, in order: no new code, existing project code, stdlib/native features,
  installed dependencies, then the smallest clear implementation.
* Avoid speculative abstractions, configuration, and dependencies.
* Keep changes focused; preserve unrelated work. Prefer deletion and boring,
  edge-case-correct code.
* Preserve validation, security, data-loss protections, and intentional error handling.

## Tools and verification

* Use the project's stack, versions, and commands.
* For Python without established conventions, prefer `uv`, `pytest`, `ruff`, and
  `ty`; use `just` when the project has a justfile. Do not install or migrate
  tools merely to match these defaults.
* Run checks proportional to the change. Reproduce bugs before editing when
  practical. Add or extend a regression test when existing coverage would miss
  the failure. Preserve assertions for behavior the project still promises.
* Report what changed, why, which checks ran, their outcomes, and any
  verification gaps.

## Releases

* Follow the project's release policy. For versioned projects without one, use
  [SemVer](https://semver.org/spec/v2.0.0.html) and release incompatible changes
  to a stable public API in a major version.
* The `$oss-pr` skill prepares the version bump during PR delivery.

## Current documentation

* Check uncertain or version-sensitive behavior against the documentation for
  the installed or pinned version. Prefer official sources and use Context7
  when it can retrieve matching library documentation.

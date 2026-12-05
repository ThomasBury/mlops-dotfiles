# Working in this checkout

* Edit [.chezmoitemplates/AGENTS.md](.chezmoitemplates/AGENTS.md) to change the
  shared defaults for Codex, OpenCode, Kilo, and Claude Code. The
  `AGENTS.md.tmpl` and `CLAUDE.md.tmpl` wrappers render that source into user
  configuration.
* Run `python3 tests/test-agent-instructions.py` from the repository root after
  changing instruction or skill delivery. The test uses temporary homes.
* See [Test before you push](CONTRIBUTING.md#test-before-you-push) for other
  checks and [Shared agent instructions](README.md#shared-agent-instructions)
  for targeted activation.

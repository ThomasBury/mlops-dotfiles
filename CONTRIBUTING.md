# Contributing / adopting these dotfiles

This repo started as a personal setup, and nothing in it is wired to
one person — so two paths exist: run it for yourself, or change it
here. Both are short.

## Why it's safe to copy

Your identity never enters the repo:

- Git name and email are asked once on first `chezmoi init` and live
  only in your local `~/.config/chezmoi/chezmoi.toml`. See
  [Git identity and private files](README.md#git-identity-and-private-files).
- Machine-only settings belong in `~/.zshrc.local` and
  `~/.gitconfig.local` — unversioned, sourced automatically when
  present.
- `~/.aws` and `~/.azure` are excluded from management entirely
  (`.chezmoiignore`), because that's where credentials live.

So adoption is: fork, swap the repo path, answer two prompts.

## Run it for yourself

1. Fork `ThomasBury/mlops-dotfiles` on GitHub.
2. In the README one-liner, replace `ThomasBury/mlops-dotfiles` with
   `YourName/mlops-dotfiles` and run it.
3. Trim the toolchain to what you use:

   ```bash
   src="$(chezmoi source-path)/private_dot_config/mise"
   $EDITOR "$src/config.toml"  # keep only your tools
   chezmoi apply ~/.config/mise
   (cd ~ && mise upgrade --global)  # install and refresh ~/.config/mise/mise.lock
   chezmoi re-add ~/.config/mise/mise.lock
   rm -rf "$src/locks" && cp -r ~/.config/mise/locks "$src/locks"
   mise lock --sidecars --global    # delete copied versions it does not list
   git -C "$src" add -A . && git -C "$src" commit -m "chore: trim toolchain to my needs"
   ```

## Make a change

Use the README workflow for [making a shared change](README.md#make-a-shared-change).

## Add or bump a tool

```bash
src="$(chezmoi source-path)/private_dot_config/mise"
$EDITOR "$src/config.toml"  # add or change the tool line
chezmoi apply ~/.config/mise
(cd ~ && mise upgrade --global)  # install and refresh ~/.config/mise/mise.lock
chezmoi re-add ~/.config/mise/mise.lock
rm -rf "$src/locks" && cp -r ~/.config/mise/locks "$src/locks"
mise lock --sidecars --global    # delete copied versions it does not list
git -C "$src" add -A . && git -C "$src" commit -m "feat: add some-tool"
```

## Test before you push

```bash
python3 tests/test-context7.py
python3 tests/test-agent-instructions.py
python3 tests/test-installers.py
tests/test-zsh.sh                # fast: syntax, isolated load, bindings
tests/docker-bootstrap.sh        # slow: full fresh-machine E2E in Docker
```

CI runs the three offline Python checks plus Zsh syntax and load checks.
It runs the Context7 history scanner and Gitleaks for other secret formats.
Binding and toolchain checks run locally and in the Docker test.
Run the Docker one before touching the `dot_zshrc` startup order or
the setup scripts — a workstation and a fresh container load
differently.

## What never lands in this repo

- Secrets: API keys, tokens, private keys. gitleaks scans every push.
- Personal data: names, emails, work hostnames. Those go in your local
  `~/.config/chezmoi/chezmoi.toml` or the `.local` override files.

If you catch yourself typing your email into a template, stop — that
value is a `chezmoi init` prompt answer, not repo content.

## House style

- Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`),
  one topic per commit.
- Shell scripts use `set -Eeuo pipefail` and stay idempotent; the
  prereqs script owns the Linux/macOS judgment calls, don't add more.

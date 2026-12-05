#!/usr/bin/env python3
"""Offline bootstrap and editor checks using temporary homes and fake commands."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
chezmoi = shutil.which("chezmoi")
assert chezmoi, "chezmoi is required"

with tempfile.TemporaryDirectory() as directory:
    base = Path(directory)
    home = base / "home: with spaces"
    home.mkdir()
    bins = base / "bin"
    bins.mkdir()
    for command in ("bash", "grep"):
        (bins / command).symlink_to(shutil.which(command))
    config = base / "chezmoi.toml"
    config.write_text('[data]\nname = "Test"\nemail = "test@example.com"\n')
    env = {**os.environ, "HOME": str(home), "PATH": str(bins), "CI": "",
           "CODEX_HOME": str(home / ".codex")}
    common = [chezmoi, "--config", str(config), "--destination", str(home),
              "--persistent-state", str(base / "state.db"), "--cache", str(base / "cache"),
              "--no-tty", "--refresh-externals=never"]

    def fake(command, script):
        path = bins / command
        path.write_text("#!/bin/sh\n" + script)
        path.chmod(0o755)

    def run(*args, source=ROOT):
        return subprocess.run([*common, "--source", str(source), *args],
                              env=env, capture_output=True, text=True)

    # Only the missing runtime library should be handed to apt; no real install.
    fake("dpkg", '[ "$2" != "libatomic1" ]\n')
    fake("apt-get", "exit 0\n")
    fake("sudo", 'printf "%s\\n" "$*" >> "$HOME/apt-calls"\n')
    for command in ("mkdir", "curl"):
        (bins / command).symlink_to(shutil.which(command))
    mise = home / ".local/bin/mise"
    mise.parent.mkdir(parents=True)
    mise.write_text("#!/bin/sh\nexit 0\n")
    mise.chmod(0o755)
    rendered = subprocess.run(
        [*common, "--source", str(ROOT), "execute-template"], env=env,
        input=(ROOT / "run_once_before_10-prereqs.sh.tmpl").read_text(),
        capture_output=True, text=True,
    )
    assert rendered.returncode == 0, rendered.stderr
    result = subprocess.run(["/bin/bash"], input=rendered.stdout, env=env,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert (home / "apt-calls").read_text().splitlines() == [
        "apt-get update", "apt-get install -y libatomic1",
    ]

    # A missing mise is fetched at the pinned version and must match its checksum.
    mise.unlink()
    (bins / "curl").unlink()
    fake("curl", '''printf '%s\\n' "$*" >> "$HOME/curl-calls"
while [ "$#" -gt 0 ]; do [ "$1" = -o ] && printf 'tampered' > "$2"; shift; done
''')
    fake("uname", 'printf "%s\\n" "$TEST_ARCH"\n')
    for command in ("mktemp", "sha256sum", "tar", "install", "rm"):
        (bins / command).symlink_to(shutil.which(command))
    for machine, platform in (("x86_64", "x64"), ("aarch64", "arm64"), ("armv7l", "armv7")):
        result = subprocess.run(["/bin/bash"], input=rendered.stdout,
                                env={**env, "TEST_ARCH": machine}, capture_output=True, text=True)
        assert result.returncode != 0 and "FAILED" in result.stdout + result.stderr, result
        assert not mise.exists()
        download = (home / "curl-calls").read_text().splitlines()[-1]
        assert "/releases/download/v" in download and download.endswith(f"-linux-{platform}.tar.gz")

    mise.write_text('#!/bin/sh\n[ -n "$TEST_SHIMS_DIR" ] || exit 1\nprintf "%s\\n" "$TEST_SHIMS_DIR"\n')
    mise.chmod(0o755)

    # Git uses gh from PATH when available, then resolves the configured shim path.
    gitconfig = run("cat", str(home / ".gitconfig"))
    assert gitconfig.returncode == 0, gitconfig.stderr
    (home / ".gitconfig").write_text(gitconfig.stdout)
    cases = (
        ("default", home / ".local/share/mise/shims", {}),
        ("xdg", base / "xdg/mise/shims", {"XDG_DATA_HOME": str(base / "xdg")}),
        ("data", base / "data/shims", {"MISE_DATA_DIR": str(base / "data")}),
        ("env", base / "env: shims", {"MISE_SHIMS_DIR": str(base / "env: shims")}),
        ("settings", base / "configured shims", {"TEST_SHIMS_DIR": str(base / "configured shims")}),
        ("path", bins, {}),
    )
    credential_env = {
        **env, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": str(home / ".gitconfig"),
        "MISE_SHIMS_DIR": "", "MISE_DATA_DIR": "", "XDG_DATA_HOME": "", "TEST_SHIMS_DIR": "",
    }
    for name, shims, overrides in cases:
        shims.mkdir(parents=True, exist_ok=True)
        gh = shims / "gh"
        gh.write_text('#!/bin/sh\n[ "$*" = "auth git-credential get" ] && '
                      f'printf "username={name}\\npassword=dummy\\n"\n')
        gh.chmod(0o755)
        result = subprocess.run(
            [shutil.which("git"), "credential", "fill"], input="protocol=https\nhost=example.invalid\n\n",
            cwd=home, env={**credential_env, **overrides}, capture_output=True, text=True,
        )
        assert result.returncode == 0, result.stderr
        assert f"username={name}\n" in result.stdout, name

    source = base / "source"
    source.mkdir()
    installer = "run_onchange_after_30-vscode-extensions.sh.tmpl"
    (source / installer).write_text((ROOT / installer).read_text())
    result = run("apply", source=source)
    assert result.returncode == 0 and "skipping" in result.stderr, result.stderr

    fake("code", '''printf '%s\\n' "$*" >> "$HOME/code-calls"
case "$1" in
  --install-extension) [ ! -f "$HOME/fail-install" ] ;;
  --list-extensions) printf 'ms-azuretools.vscode-docker\\nms-azuretools.vscode-containers\\n' ;;
esac
''')
    # Making code available changes the rendered hash; failed installs retry.
    (home / "fail-install").touch()
    result = run("apply", source=source)
    assert result.returncode != 0 and "FAILED to install" in result.stderr
    calls = (home / "code-calls").read_text()
    assert "--install-extension" in calls and "--uninstall-extension" not in calls
    (home / "fail-install").unlink()
    result = run("apply", source=source)
    assert result.returncode == 0, result.stderr
    calls = (home / "code-calls").read_text()
    assert "--uninstall-extension ms-azuretools.vscode-docker" in calls
    assert run("apply", source=source).returncode == 0
    assert (home / "code-calls").read_text() == calls

assert "theme = Gruvbox Material Dark" in (ROOT / "private_dot_config/ghostty/config").read_text().splitlines()

print("PASS: prerequisites, editor installation, skips, retries, and repeat apply")

# dotfiles

Single home for personal configuration.

## Install

Run these commands in a macOS or Linux shell. On Windows, open your WSL distro and clone into its Linux home directory
(`~/.dotfiles`), rather than under `/mnt/c`. Setup configures the tools running inside that distro.

```bash
git clone git@github.com:p-ba/.dotfiles.git ~/.dotfiles
~/.dotfiles/scripts/setup.sh --dry-run
~/.dotfiles/scripts/setup.sh
```

Setup requires Bash and Git. Start a new shell after linking. If you already have a `~/.bash_profile`, make sure it
sources `~/.profile`. Install the tools you use inside the same environment: the project picker needs Zsh and `fzf`, and
uses `tmux` for sessions. The Neovim config uses `vim.pack` (Neovim 0.12+). For clipboard support, install
`wl-clipboard` on Wayland/WSLg or `xclip` on X11. Git signs commits by default; configure a GPG key or run
`git config --file ~/.gitconfig.local commit.gpgsign false` on machines where you do not sign commits.

## Layout

This repo mirrors `$HOME` where practical:

- `.config/nvim` -> `${XDG_CONFIG_HOME:-~/.config}/nvim`
- `.config/ghostty/config` -> `~/Library/Application Support/com.mitchellh.ghostty/config` (macOS), or
  `${XDG_CONFIG_HOME:-~/.config}/ghostty/config` (Linux)
- `.codex/rules` -> `~/.codex/rules`
- `.claude/settings.json` -> `~/.claude/settings.json`
- `.claude/CLAUDE.md` -> `~/.claude/CLAUDE.md`
- `.claude/agents` -> `~/.claude/agents`
- `.claude/hooks` -> `~/.claude/hooks`
- `.config/sublime-text/Packages/User` -> `~/Library/Application Support/Sublime Text/Packages/User` (macOS) or
  `${XDG_CONFIG_HOME:-~/.config}/sublime-text/Packages/User` (Linux)
- `.emacs.d` -> `~/.emacs.d`
- shell/git/tmux/ripgrep files -> their normal home paths

Vim config is intentionally not included.

## Notes

- The Ctrl-F project picker searches `~/Projects` on Linux/WSL and `/Volumes/Projects` on macOS. Set
  `export DOTFILES_PROJECTS_DIR="/path/to/projects"` in `~/.profile.local` to use another root.
- Existing targets are backed up under `~/.dotfiles-backup/<timestamp>/` before symlinking.
- Emacs' nested `.git` directory was removed from `.emacs.d` during migration.
- `~/.codex` is always a real, local Codex runtime directory. It holds auth, sessions, caches, plugins, and the
  user-owned `config.toml`; none of that runtime state is linked into or tracked by this repository.
- Setup links only Codex command rules (`rules/`) from Git. It does not seed, compare, or overwrite the local
  `~/.codex/config.toml`.
- A legacy whole-directory `~/.codex` symlink is backed up without following it and replaced with a real directory.
  Migrate runtime state from the old referent before running setup on a legacy installation; the 2026-08-14 upgrade of
  this repository performed that move in place. An existing local `rules/` directory is backed up before linking.
- `~/.claude` is likewise a real, local Claude Code runtime directory (sessions, projects, plugins, caches, history).
  Setup links only the durable user `settings.json`, global guidance (`CLAUDE.md`), custom agents (`agents/`), and hook
  scripts (`hooks/`) from Git; missing sources are skipped. Project-level `.claude/settings.local.json` files stay
  ignored and are unrelated to this user-level link.
- A Claude Code `Stop` hook (`hooks/notify-on-stop.py`) shows a desktop notification with the project name and the first
  line of Claude's reply when the main session finishes a task. Subagent and in-process teammate stops are skipped, as
  are turns that end while background agents or workflows are still running. On macOS, `brew install terminal-notifier`
  and allow its notifications to make them clickable: a click brings the terminal app (Ghostty by default) forward and
  switches the most recently used tmux client to Claude's pane. Without it, `osascript` shows a plain notification
  (allow Script Editor's notifications if none appear); Linux uses `notify-send` when installed.
- Codex uses its default subagents. Shell aliases keep `codex` on its normal approval safeguards, `c` is the same
  command, and `ca` opts into automatic approval review.
- On macOS, setup runs `scripts/macos-default-editor.sh` to make Sublime Text the Finder default for plain-text and
  common source-code types (including `.ts`, which macOS also maps to MPEG-2 video). HTML, SVG, RTF, and CSV keep their
  existing apps. The script can be run on its own and accepts `--dry-run`.
- Git identity and other machine-specific Git settings live in `~/.gitconfig.local`, which is included by the tracked
  `.gitconfig` but remains outside this repository. On first setup, the script prompts for your name and email and
  creates this file outside the repository.

## Development

The repository conventions are documented in [STYLE.md](STYLE.md). Run all checks with:

```bash
scripts/lint
```

On macOS, install the syntax-validator runtimes with Homebrew. Homebrew packages follow the current macOS bottle; the
dedicated lint tools below are installed at the exact versions used by CI:

```bash
brew install emacs git libxml2 ripgrep tmux zsh
export PATH="$(brew --prefix libxml2)/bin:$PATH"
rustup toolchain install 1.89.0 --profile minimal --no-self-update
cargo +1.89.0 install stylua --version 2.5.2 --locked
npm install --global @taplo/cli@0.7.0 deno@2.5.0 markdownlint-cli2@0.18.1 prettier@3.8.1
uv tool install ruff==0.12.10
uv tool install yamllint==1.37.1
```

Install the exact ShellCheck release separately; the checksum selection covers both macOS architectures:

```bash
shellcheck_version=v0.11.0
case "$(uname -m)" in
  arm64) shellcheck_arch=aarch64; shellcheck_sha256=56affdd8de5527894dca6dc3d7e0a99a873b0f004d7aabc30ae407d3f48b0a79 ;;
  x86_64) shellcheck_arch=x86_64; shellcheck_sha256=3c89db4edcab7cf1c27bff178882e0f6f27f7afdf54e859fa041fca10febe4c6 ;;
  *) echo "unsupported architecture" >&2; exit 1 ;;
esac
shellcheck_tmp="$(mktemp -d)"
shellcheck_archive="shellcheck-${shellcheck_version}.darwin.${shellcheck_arch}.tar.xz"
curl --fail --location --output "$shellcheck_tmp/$shellcheck_archive" \
  "https://github.com/koalaman/shellcheck/releases/download/$shellcheck_version/$shellcheck_archive"
echo "$shellcheck_sha256  $shellcheck_tmp/$shellcheck_archive" | shasum -a 256 --check
tar --extract --xz --file "$shellcheck_tmp/$shellcheck_archive" --directory "$shellcheck_tmp"
install -m 0755 "$shellcheck_tmp/shellcheck-$shellcheck_version/shellcheck" "$HOME/.local/bin/shellcheck"
```

The lint command fails with a list of missing tools instead of silently skipping a language. CI pins the runner, action
commits, language runtimes, and dedicated lint-tool versions before running the complete command.

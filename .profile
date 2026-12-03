export PROFILE_LOADED=1
case "$(uname -s)" in
  Darwin)
    if [ -x /opt/homebrew/bin/brew ]; then
        eval "$(/opt/homebrew/bin/brew shellenv sh)"
    fi
    if [ -d "${HOMEBREW_PREFIX:-/usr/local}/opt/openjdk/bin" ]; then
        export PATH="${HOMEBREW_PREFIX:-/usr/local}/opt/openjdk/bin:$PATH"
    fi
    export PATH="/Applications/Sublime Text.app/Contents/SharedSupport/bin:$PATH"
    toolbox_data="$HOME/Library/Application Support"
    export PNPM_HOME="${PNPM_HOME:-$HOME/Library/pnpm}"
    ;;
  *)
    toolbox_data="${XDG_DATA_HOME:-$HOME/.local/share}"
    export PNPM_HOME="${PNPM_HOME:-$toolbox_data/pnpm}"
    ;;
esac
if [ -d "$toolbox_data/JetBrains/Toolbox/scripts" ]; then
    export PATH="$PATH:$toolbox_data/JetBrains/Toolbox/scripts"
fi
unset toolbox_data
if [ -d "$HOME/.docker/bin" ]; then
    export PATH="$PATH:$HOME/.docker/bin"
fi
export EDITOR=vim
export RIPGREP_CONFIG_PATH="$HOME/.ripgreprc"

export PATH="$PATH:$HOME/.local/bin"
export PATH="$PATH:$HOME/.composer/vendor/bin"
export PATH="$HOME/.local/nvim/bin:$PATH"
export PATH="$HOME/.local/vim/bin:$PATH"

if [ -r "$HOME/.phpbrew/bashrc" ]; then
    . "$HOME/.phpbrew/bashrc"
fi

# NVM: load on first use (sourcing nvm.sh adds ~1s+ to every shell)
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [ -d "$NVM_DIR/versions/node" ]; then
    NVM_DEFAULT_VERSION=$(ls -1 "$NVM_DIR/versions/node" | sort -V | tail -n 1)
    if [ -n "$NVM_DEFAULT_VERSION" ]; then
        export PATH="$NVM_DIR/versions/node/$NVM_DEFAULT_VERSION/bin:$PATH"
    fi
    unset NVM_DEFAULT_VERSION
fi

# pnpm
case ":$PATH:" in
  *":$PNPM_HOME:"*) ;;
  *) export PATH="$PNPM_HOME:$PATH" ;;
esac
# pnpm end

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"
# bun end

# Use Sublime Text's normal window reuse; ProjectSidebarRestore adds opened roots.
subl() {
    command subl "$@"
}

export PATH="$HOME/go/bin:$PATH"

export PYENV_ROOT="$HOME/.pyenv"
if [ -d "$PYENV_ROOT/bin" ]; then
    export PATH="$PYENV_ROOT/bin:$PATH"
fi
if [ -d "$PYENV_ROOT/shims" ]; then
    export PATH="$PYENV_ROOT/shims:$PATH"
fi

if [ -r "$HOME/.cargo/env" ]; then
    . "$HOME/.cargo/env"
fi

# Load local environment settings and credentials when available.
if [ -r "$HOME/.profile.local" ]; then
    . "$HOME/.profile.local"
fi

# Use the Codex launcher shipped with ChatGPT.app so one app update covers both.
if [ -x "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex" ]; then
    export PATH="/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin:$PATH"
fi

# Login Bash reads .profile instead of .bashrc (including in WSL).
case $- in
    *i*) if [ -n "${BASH_VERSION:-}" ] && [ -z "${DOTFILES_BASHRC_LOADED:-}" ] && [ -r "$HOME/.bashrc" ]; then
             . "$HOME/.bashrc"
         fi ;;
esac

case $- in
    *i*) ;;
    *) return ;;
esac

DOTFILES_BASHRC_LOADED=1
if [ -z "${PROFILE_LOADED:-}" ] && [ -r "$HOME/.profile" ]; then
    . "$HOME/.profile"
fi

[ -f ~/.fzf.bash ] && source ~/.fzf.bash
[ -t 0 ] && stty -ixon 2>/dev/null || true

if command -v nvim >/dev/null 2>&1; then
    alias vim='nvim'
fi

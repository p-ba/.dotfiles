#!/bin/sh
set -eu

src=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
bin="$HOME/.local/bin"
lib="$HOME/.local/share/artifact-preview/lib"
label=local.artifact-preview
domain="gui/$(id -u)"
agent="$HOME/Library/LaunchAgents/$label.plist"

mkdir -p "$bin" "$(dirname "$agent")"
(umask 077; mkdir -p "$lib")
/usr/bin/python3 -m pip --disable-pip-version-check install --quiet --upgrade --only-binary=:all: \
    --require-hashes --target "$lib" -r "$src/requirements.txt"

# The published standalone bundle includes its diagram engines; no CDN at view time.
digest=581ed7d74bd9048d0e3a91363927d72ef22942d7722546b27f7cc29e35390eb8
if ! printf '%s  %s\n' "$digest" "$lib/mermaid.min.js" | shasum -a 256 -c - >/dev/null 2>&1; then
    bundle=$(mktemp "$lib/mermaid.XXXXXX")
    trap 'rm -f "$bundle"' EXIT
    curl -fsSL --retry 2 https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js -o "$bundle"
    printf '%s  %s\n' "$digest" "$bundle" | shasum -a 256 -c - >/dev/null
    mv "$bundle" "$lib/mermaid.min.js"
fi
for file in render.py diagrams.js document.css; do
    install -m 600 "$src/$file" "$lib/$file"
done
PYTHONPATH="$lib" /usr/bin/python3 -c 'from render import page'
install -m 700 "$src/artifactory" "$bin/artifactory"
install -m 700 "$src/artifact-preview" "$bin/artifact-preview"
install -m 700 "$src/mermaid-preview" "$bin/mermaid-preview"

tmp=$(mktemp "${agent}.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cp "$src/$label.plist.in" "$tmp"
/usr/bin/plutil -insert ProgramArguments.0 -string "$bin/artifactory" "$tmp"
/usr/bin/plutil -lint "$tmp" >/dev/null
mv "$tmp" "$agent"
if launchctl print "$domain/$label" >/dev/null 2>&1; then
    launchctl bootout "$domain/$label"
fi
launchctl bootstrap "$domain" "$agent"
printf 'Installed %s\n' "$bin/artifactory"

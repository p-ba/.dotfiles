# Artifactory: local previews for OpenCode

`artifactory path/to/file` prints a stable URL at `http://127.0.0.1:8765`.
Open it in a browser and refresh after editing the file. No browser extension is required.

| File | Preview |
| --- | --- |
| `.md`, `.markdown` | Formatted Markdown, tables, task lists and fenced `mermaid` diagrams |
| `.mmd`, `.mermaid` | A standalone diagram, or an error with the original source |
| Everything else | The original bytes and media type, including byte ranges for video seeking |

**Raw** opens the original Markdown or Mermaid file. Rendering is local: Markdown is converted on request;
the browser draws diagrams using a bundled Mermaid library. HTML inside Markdown is displayed as text.
External hyperlinks are clickable; previewing a document does not fetch its remote images.

```mermaid
flowchart LR
    A[OpenCode] --> B[Local artifact URL]
    B --> C[Markdown or Mermaid preview]
    B --> D[Native media player]
```

## Relative links and images

By default a link grants access to just one file. To browse a set of related files, choose its directory explicitly:

```sh
artifactory --root ./docs ./docs/README.md
```

Relative links and images inside that directory work, including links to other Markdown documents and diagrams.
Anyone on this Mac with the project URL can access non-hidden regular files under the chosen root. Choose the
artifact directory, not your entire home directory. There is no directory listing.

## Install or update on macOS

Requires a logged-in macOS user, `/usr/bin/python3` with pip, and network access for installation.
The installer verifies pinned dependencies; previews work offline afterwards. From this directory:

```sh
./install.sh
~/.local/bin/artifactory --root . ./README.md
```

The installer copies the helpers to `~/.local/bin`, installs the per-user
LaunchAgent in `~/Library/LaunchAgents`, and starts or restarts the server.
Run it again after pulling source changes. The agent starts at login.

For automatic links, merge [`opencode-instructions.md`](opencode-instructions.md)
into your global OpenCode `AGENTS.md` (normally `~/.config/opencode/AGENTS.md`).
The installer does not edit agent instructions. There is no Codex integration.

## Source and local state

- [`artifactory`](artifactory): registration CLI and HTTP server (`--serve`).
- [`render.py`](render.py), [`diagrams.js`](diagrams.js), [`document.css`](document.css): document preview.
- [`local.artifact-preview.plist.in`](local.artifact-preview.plist.in): launchd configuration. The installer fills in
  the executable path.
- `artifact-preview` and `mermaid-preview`: compatibility commands for older callers. Previous file URLs also work.
- `~/.local/share/artifact-preview/files.sqlite`: per-user registry of file paths and opaque link IDs. Keep this runtime
  data on the machine to preserve links. Artifacts remain in their original locations.

To check the service: `launchctl print "gui/$(id -u)/local.artifact-preview"`.
To remove autostart, run `launchctl bootout "gui/$(id -u)/local.artifact-preview"`
and remove `~/Library/LaunchAgents/local.artifact-preview.plist`.

After installation, run `/usr/bin/python3 test_preview.py` from this directory for the isolated HTTP smoke tests.

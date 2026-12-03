# Local artifact previews

When you create or update a file intended for the user to view, run
`"$HOME/.local/bin/artifactory" "<path to file>"` and include the exact
printed URL as a descriptive Markdown link. Markdown and Mermaid render in
the browser preview. Use `--root "<artifact directory>"` only when the user
wants linked files from that directory included; otherwise register just the file.

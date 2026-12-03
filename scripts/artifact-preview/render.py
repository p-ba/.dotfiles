"""Render documents without treating their contents as trusted markup."""
import html
import re
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import mistune


MARKDOWN = {".md", ".markdown"}
DIAGRAM = {".mmd", ".mermaid"}
FORMATS = MARKDOWN | DIAGRAM


def diagram(code):
    return f'<figure class="diagram"><pre>{html.escape(code)}</pre></figure>\n'


class Document(mistune.HTMLRenderer):
    def __init__(self, path, root, prefix):
        super().__init__(escape=True)
        self.path, self.root, self.prefix = path, root, prefix
        self.slugs = set()

    def destination(self, url, image=False):
        if url.startswith("#") and not image:
            return url
        try:
            parts = urlsplit(url)
            if parts.scheme:
                if not image and parts.scheme.lower() in {"https", "http", "mailto"}:
                    return url
                return None
            local = unquote(parts.path)
            if not self.root or not local or parts.netloc or local.startswith(("/", "\\")) or "\\" in local:
                return None
            target = (self.path.parent / local).resolve()
            rel = target.relative_to(self.root)
            if any(p.startswith(".") for p in rel.parts):
                return None
            return self.prefix + quote(rel.as_posix()) + ("#" + parts.fragment if parts.fragment else "")
        except (OSError, ValueError, RuntimeError):
            return None

    def link(self, text, url, title=None):
        dest = self.destination(url)
        if dest:
            return super().link(text, dest, title)
        return f'<span title="Link unavailable in this preview">{text}</span>'

    def image(self, text, url, title=None):
        dest = self.destination(url, image=True)
        if dest:
            return super().image(text, dest, title)
        return f'<span class="muted">[Image: {html.escape(mistune.util.striptags(text) or url)}]</span>'

    def block_code(self, code, info=None):
        if (info or "").split()[:1] == ["mermaid"]:
            return diagram(code)
        return super().block_code(code, info)

    def heading(self, text, level, **attrs):
        label = html.unescape(mistune.util.striptags(text)).lower()
        base = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", label).strip()) or "section"
        slug, n = base, 0
        while slug in self.slugs:
            n += 1
            slug = f"{base}-{n}"
        self.slugs.add(slug)
        return f'<h{level} id="{html.escape(slug, quote=True)}">{text}</h{level}>\n'


def page(path: Path, source, raw, nonce, root=None, prefix="", error=None):
    if error:
        body = f'<p role="alert">{html.escape(error)}</p>'
    elif path.suffix.lower() in DIAGRAM:
        body = diagram(source)
    else:
        markdown = mistune.create_markdown(renderer=Document(path, root, prefix),
                                          plugins=["table", "strikethrough", "task_lists"])
        body = markdown(source)
    scripts = ""
    if '<figure class="diagram">' in body:
        scripts = "".join(f'<script nonce="{nonce}" defer src="/ui/{name}"></script>'
                          for name in ("mermaid.min.js", "diagrams.js"))
    name = html.escape(path.name)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} · Artifactory</title><link rel="stylesheet" href="/ui/document.css">{scripts}</head>
<body><header><b>Artifactory</b><span>{name}</span><a href="{html.escape(raw, quote=True)}">Raw</a></header>
<main>{body}</main></body></html>""".encode()

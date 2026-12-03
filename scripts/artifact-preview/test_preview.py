"""Exercise the installed dependencies with an isolated registry and HTTP server."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


SOURCE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("artifactory", str(SOURCE / "artifactory"))
spec = importlib.util.spec_from_loader(loader.name, loader)
app = importlib.util.module_from_spec(spec)
loader.exec_module(app)


class PreviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        app.DATA = Path(cls.tmp.name).resolve()
        cls.root = app.DATA / "docs"
        cls.root.mkdir()
        cls.md = cls.root / "guide.md"
        cls.md.write_text("# Guide\n\n<script>ignore()</script>\n\n[Diagram](a.mmd)\n\n"
                          "![Logo](logo.png)\n\n```mermaid\nflowchart LR\nA-->B\n```\n", encoding="utf-8")
        (cls.root / "a.mmd").write_text("graph LR; A-->B", encoding="utf-8")
        (cls.root / "logo.png").write_bytes(b"image bytes")
        (cls.root / ".hidden").write_bytes(b"hidden")
        os.symlink(app.DATA, cls.root / "outside")
        key = "a" * 32
        with app.registry() as db:
            db.execute("INSERT INTO roots VALUES (?, ?)", (str(cls.root), key))
            db.execute("INSERT INTO artifacts VALUES (?, ?)", (str(cls.md), key))
        cls.server = app.ThreadingHTTPServer((app.HOST, 0), app.Viewer)
        app.PORT = cls.server.server_port
        cls.base = f"http://{app.HOST}:{app.PORT}"
        cls.project = f"/p/{key}/"
        cls.single = app.route(key, cls.md)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()
        cls.tmp.cleanup()

    def get(self, path, **kwargs):
        return urlopen(Request(self.base + path, **kwargs), timeout=5)

    def test_isolated_document_and_raw(self):
        with self.get(self.single) as r:
            text = r.read().decode()
            self.assertEqual(r.headers.get_content_type(), "text/html")
            self.assertIn('<h1 id="guide">Guide', text)
            self.assertIn("&lt;script&gt;", text)
            self.assertIn('<figure class="diagram">', text)
            self.assertNotIn('href="a.mmd"', text)
            self.assertNotIn('src="logo.png"', text)
        with self.get(self.single + "?raw=1") as r:
            self.assertEqual(r.read(), self.md.read_bytes())

    def test_project_navigation(self):
        with self.get(self.project + "guide.md") as r:
            text = r.read().decode()
            self.assertIn(f'href="{self.project}a.mmd"', text)
            self.assertIn(f'src="{self.project}logo.png"', text)
        with self.get(self.project + "a.mmd") as r:
            self.assertIn(b'<figure class="diagram">', r.read())
        for route in (".hidden", "outside/files.sqlite", "%2e%2e/files.sqlite"):
            with self.subTest(route=route), self.assertRaises(HTTPError) as err:
                self.get(self.project + route)
            self.assertEqual(err.exception.code, 404)

    def test_native_media_and_ranges(self):
        with self.get(self.project + "logo.png", headers={"Range": "bytes=0-4"}) as r:
            self.assertEqual(r.status, 206)
            self.assertEqual(r.headers.get_content_type(), "image/png")
            self.assertEqual(r.read(), b"image")

    def test_non_utf8_has_raw_fallback(self):
        bad = self.root / "bad.md"
        bad.write_bytes(b"\xff")
        with self.get(self.project + "bad.md") as r:
            self.assertIn(b"not UTF-8", r.read())
        with self.get(self.project + "bad.md?raw=1") as r:
            self.assertEqual(r.read(), bad.read_bytes())


if __name__ == "__main__":
    unittest.main()

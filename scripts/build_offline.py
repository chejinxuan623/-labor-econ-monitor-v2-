"""Rebuild offline-preview.html from dist/ (single-file, data embedded)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
dist = ROOT / "dist"
html = (dist / "index.html").read_text(encoding="utf-8")
css = (dist / "style.css").read_text(encoding="utf-8")
js = (dist / "app.js").read_text(encoding="utf-8")
data = json.loads((dist / "data.json").read_text(encoding="utf-8"))

needle = "let r=await fetch('data.json');if(!r.ok)throw Error('data');D=await r.json();"
repl = "D=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
assert needle in js
js = js.replace(needle, repl)

html = html.replace('<link rel="stylesheet" href="style.css">', "<style>" + css + "</style>")
html = html.replace('<script src="app.js" defer></script>', "<script>" + js + "</script>")
assert "<script src=" not in html and 'href="style.css"' not in html
(ROOT / "offline-preview.html").write_text(html, encoding="utf-8")
print("offline-preview.html", len(html))

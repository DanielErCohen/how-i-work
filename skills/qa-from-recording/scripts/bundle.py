#!/usr/bin/env python3
"""Bundle a QA run page folder into one self-contained HTML file.

  python3 bundle.py <page-folder> <out.html>

Inlines local stylesheets, scripts, the icon, every url(...) in the CSS (fonts, images), every image file that
issues.js or mocks.js names (shots by short name or path, picks by path), and writes the result to <out.html>.
The page still works offline: saving falls back to localStorage plus the Download answers button.
Missing optional files (mock-app.css) are dropped; other missing files are reported and left as they are.
Only files inside the page folder are inlined. A reference that resolves outside it (../secret.txt, an absolute path,
a symlink out of the folder) is reported and left as it is. So is a reference that resolves to a missing file
(a dangling symlink).
"""
import base64, json, mimetypes, os, re, sys

IMG = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg")
MIME = {".ttf": "font/ttf", ".otf": "font/otf", ".woff": "font/woff", ".woff2": "font/woff2", ".svg": "image/svg+xml",
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}
warn = []
ROOT = ""


def inside(path):
    """True when the resolved path lies inside the page folder."""
    try:
        return os.path.commonpath([ROOT, os.path.realpath(path)]) == ROOT
    except ValueError:
        return False


def data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    mime = MIME.get(ext) or mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        return "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode())


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def css_inline(css, base):
    def fix(m):
        ref = m.group(2).strip()
        if re.match(r"(data:|https?:|#|//)", ref):
            return m.group(0)
        p = os.path.normpath(os.path.join(base, ref.split("?")[0].split("#")[0]))
        if not inside(p):
            warn.append("outside the page folder, not inlined: %s" % ref)
            return m.group(0)
        if os.path.isfile(p):
            return "url(%s)" % data_uri(p)
        warn.append("missing file in CSS: %s" % ref)
        return m.group(0)
    return re.sub(r"""url\(\s*(['"]?)([^)'"]+)\1\s*\)""", fix, css)


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: bundle.py <page-folder> <out.html>")
    global ROOT
    root, out = os.path.realpath(sys.argv[1]), sys.argv[2]
    ROOT = root
    if not os.path.isfile(os.path.join(root, "index.html")):
        sys.exit("bundle.py: no index.html in %s" % root)
    html = read(os.path.join(root, "index.html"))

    def link(m):
        tag = m.group(0)
        href = re.search(r'href="([^"]+)"', tag)
        rel = re.search(r'rel="([^"]+)"', tag)
        if not href or not rel or re.match(r"(https?:|data:|//)", href.group(1)):
            return tag
        p = os.path.join(root, href.group(1))
        if not inside(p):
            warn.append("outside the page folder, not inlined: %s" % href.group(1))
            return tag
        if os.path.islink(p) and not os.path.exists(p):
            warn.append("broken link, not inlined: %s" % href.group(1))
            return tag
        if not os.path.isfile(p):
            if href.group(1) != "mock-app.css":
                warn.append("missing file: %s" % href.group(1))
            return "" if rel.group(1) == "stylesheet" else tag
        if rel.group(1) == "stylesheet":
            return "<style>" + css_inline(read(p), os.path.dirname(p)) + "</style>"
        if rel.group(1) == "icon":
            return '<link rel="icon" href="%s">' % data_uri(p)
        return tag
    html = re.sub(r"<link\b[^>]*>", link, html)

    js_texts = {}

    def script(m):
        src = m.group(1)
        if re.match(r"(https?:|data:|//)", src):
            return m.group(0)
        p = os.path.join(root, src)
        if not inside(p):
            warn.append("outside the page folder, not inlined: %s" % src)
            return m.group(0)
        if not os.path.isfile(p):
            warn.append("missing file: %s" % src)
            return m.group(0)
        js_texts[src] = read(p)
        return "<script>@@JS:%s@@</script>" % src
    html = re.sub(r'<script src="([^"]+)"></script>', script, html)

    # Every image file in the folder that the scripts name, by path or by short shot name.
    imgs, files = {}, []
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith(IMG):
                full = os.path.join(d, f)
                if not os.path.exists(full):
                    warn.append("broken link, not inlined: %s" % os.path.relpath(full, root))
                elif inside(full):
                    files.append(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    names = set()
    for t in js_texts.values():
        names.update(re.findall(r"""['"]([^'"\n]+)['"]""", t))
    for rel in files:
        stem = os.path.splitext(rel)[0]
        short = rel[len("shots/"):] if rel.startswith("shots/") else None
        hit = rel in names or (short and (short in names or os.path.splitext(short)[0] in names)) or stem in names
        if hit:
            imgs[rel] = data_uri(os.path.join(root, rel))
    # literal paths inside the scripts (for example picks/x.png in a mock) become data URIs in place
    for key, text in list(js_texts.items()):
        for rel in files:
            if rel.startswith("shots/"):
                continue
            if rel in text and rel in imgs:
                text = text.replace(rel, imgs[rel])
        js_texts[key] = text
    # image names that issues.js lists but that are not on disk
    for t in [js_texts.get("issues.js", "")]:
        for m in re.finditer(r"""\[\s*['"]([^'"\n]+)['"]\s*,\s*['"][^'"\n]*['"]\s*\]""", t):
            n = m.group(1)
            p = n if "/" in n else "shots/" + n
            if not p.lower().endswith(IMG):
                p += ".jpg"
            if p not in imgs and p not in files:
                warn.append("shot not found: %s" % p)

    def put_js(m):
        text = js_texts[m.group(1)].replace("</script", "<\\/script")
        if m.group(1) == "issues.js":
            text = "window.IMGS=%s;\n" % json.dumps(imgs).replace("</", "<\\/") + text
        return "<script>" + text + "</script>"
    html = re.sub(r"<script>@@JS:([^@]+)@@</script>", put_js, html)

    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote %s, %.0f KB, %d images embedded" % (out, os.path.getsize(out) / 1024, len(imgs)))
    for w in sorted(set(warn)):
        print("warning: " + w, file=sys.stderr)


if __name__ == "__main__":
    main()

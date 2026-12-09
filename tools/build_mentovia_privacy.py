#!/usr/bin/env python3
"""Builds Mentovia's privacy and terms pages from the app's own text (studio #1055, terms studio #1165).

    python3 tools/build_mentovia_privacy.py            # privacy + terms

Terms: src/legal/mentovia/terms-*.md, same rule, written to terms/mentovia/ and the language folders.

Source: src/legal/mentovia/privacy-{en,es,fr-CA,pt-BR}.md, byte-identical copies of
solevia-apps apps/mentovia/src/lib/legal/privacy-*.md (branch claude/arali-mvp), which the app
shows in Settings. The web page and the app must say the same thing, so never edit the HTML:
copy the new .md files here and re-run this script.

Writes privacy/mentovia/, es/privacy/mentovia/, fr/privacy/mentovia/, pt/privacy/mentovia/.
Section 8 ("Your rights and choices") gets id="delete" (the store data-deletion link points there).
Python 3, no dependencies; handles only the Markdown the policy uses (headings, paragraphs,
bullets, numbered lists, tables, **bold**, *italic*).
"""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "legal" / "mentovia"
BASE = "https://solevia.app"
SLUG = "mentovia"

DOC = "privacy"  # "privacy" or "terms"; set by main()

# code -> (source file suffix, URL prefix, html lang, hreflang, switch label, home link)
LANGS = {
    "en": ("en.md", "", "en", "en", "English", "/"),
    "pt": ("pt-BR.md", "/pt", "pt-BR", "pt-BR", "Português", "/pt/"),
    "es": ("es.md", "/es", "es-419", "es-419", "Español", "/es/"),
    "fr": ("fr-CA.md", "/fr", "fr-CA", "fr-CA", "Français", "/"),
}


def path(code):
    return f"{LANGS[code][1]}/{DOC}/{SLUG}/"


def inline(text):
    s = html.escape(text, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\b([\w.+-]+@solevia\.app)\b", r'<a href="mailto:\1">\1</a>', s)
    return s


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render(md):
    """Returns (title, updated line html, body html)."""
    lines = md.rstrip("\n").split("\n")
    title, updated, out, i = "", "", [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            i += 1
            continue
        if not updated and line.startswith("**") and not out:
            updated = inline(line.strip())
            i += 1
            continue
        if line.startswith("## "):
            text = line[3:].strip()
            num = re.match(r"(\d+)\.", text)
            ident = ("delete" if DOC == "privacy" and num.group(1) == "8" else f"s{num.group(1)}") if num else ""
            out.append(f'<h2 id="{ident}">{inline(text)}</h2>')
            i += 1
            continue
        if line.startswith("### "):
            out.append(f"<h3>{inline(line[4:].strip())}</h3>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
            t = ['<div class="table"><table>', "<thead><tr>"]
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(
                    f'<td data-label="{html.escape(re.sub(r"[*]", "", h))}">{inline(c)}</td>'
                    for h, c in zip(head, r)) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if line.startswith("- ") or re.match(r"\d+\. ", line):
            ordered = not line.startswith("- ")
            items = []
            while i < len(lines) and (lines[i].startswith("- ") if not ordered else re.match(r"\d+\. ", lines[i])):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |\d+\. )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return title, updated, "\n    ".join(out)


CSS = """  :root{--bg:#0b0721;--text:#f5f3ff;--muted:#a5a0c9;--accent:#c4b5fd;--line:rgba(165,160,201,.18);}
  *{margin:0;padding:0;box-sizing:border-box;}
  body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
       background:linear-gradient(160deg,var(--bg),#160b3a);color:var(--text);min-height:100vh;
       line-height:1.65;padding:48px 16px;}
  .wrap{max-width:760px;margin:0 auto;}
  a{color:var(--accent);overflow-wrap:anywhere;}
  .home{display:inline-block;font-size:.85rem;color:var(--muted);margin-bottom:26px;text-decoration:none;}
  .home:hover{color:var(--accent);}
  h1{font-size:2rem;letter-spacing:-.02em;margin-bottom:4px;}
  .updated{color:var(--muted);font-size:.85rem;margin-bottom:28px;}
  h2{font-size:1.15rem;margin:32px 0 8px;scroll-margin-top:16px;}
  h3{font-size:1rem;margin:22px 0 6px;color:var(--text);}
  p{color:#d9d5f0;margin:10px 0;}
  ul,ol{margin:10px 0 10px 22px;color:#d9d5f0;}
  li{margin:5px 0;}
  strong{color:var(--text);}
  .table{overflow-x:auto;margin:12px 0;border:1px solid var(--line);border-radius:12px;}
  table{border-collapse:collapse;width:100%;font-size:.88rem;color:#d9d5f0;}
  th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line);min-width:9rem;}
  th{color:var(--text);background:rgba(196,181,253,.08);font-weight:600;}
  tr:last-child td{border-bottom:0;}
  @media (max-width:600px){
    .table{overflow:visible;border:0;}
    table,tbody,tr,td{display:block;width:100%;}
    thead{display:none;}
    tr{border:1px solid var(--line);border-radius:12px;margin:0 0 10px;overflow:hidden;}
    td{min-width:0;border-bottom:1px solid var(--line);}
    td:first-child{background:rgba(196,181,253,.08);color:var(--text);}
    td[data-label]:not([data-label=""]):not(:first-child)::before{content:attr(data-label);display:block;
      font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin-bottom:2px;}
    tr:last-child td{border-bottom:1px solid var(--line);}
    tr td:last-child{border-bottom:0;}
  }
  .langs{font-size:.85rem;color:var(--muted);margin:-12px 0 22px;}
  .langs [aria-current]{color:var(--text);font-weight:600;}
  footer{margin-top:40px;padding-top:18px;border-top:1px solid var(--line);font-size:.82rem;color:var(--muted);}"""


def page(code):
    src, _, lang, _, _, home = LANGS[code]
    src = f"{DOC}-{src}"
    title, updated, body = render((SRC / src).read_text(encoding="utf-8"))
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{LANGS[c][3]}" href="{BASE}{path(c)}" />' for c in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{BASE}{path("en")}" />'
    switch = " · ".join(
        f'<span aria-current="true">{LANGS[c][4]}</span>' if c == code
        else f'<a href="{path(c)}" hreflang="{LANGS[c][3]}" lang="{LANGS[c][3]}">{LANGS[c][4]}</a>'
        for c in LANGS
    )
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(title)} · Sole Via Entertainment</title>
<link rel="canonical" href="{BASE}{path(code)}" />
{alts}
<!-- GENERATED by tools/build_mentovia_privacy.py from src/legal/mentovia/{src}. Do not edit by hand. -->
<style>
{CSS}
</style>
</head>
<body>
  <div class="wrap">
    <a class="home" href="{home}">← Sole Via Entertainment</a>
    <div class="langs">{switch}</div>
    <h1>{inline(title)}</h1>
    <div class="updated">{updated}</div>
    {body}
    <footer>© 2026 Sole Via Entertainment LLC · <a href="{home}">solevia.app</a></footer>
  </div>
</body>
</html>
"""


def main():
    global DOC
    for DOC in sys.argv[1:] or ["privacy", "terms"]:
        for code in LANGS:
            out = ROOT / path(code).lstrip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(code), encoding="utf-8")
            print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()

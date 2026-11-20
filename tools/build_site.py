"""Genere index.html a la racine : visualiseur statique de la base Open Knowledge.

Le contenu n'est pas saisi ici : il est lu depuis doc/pendulum/*.md, qui reste
la source de verite. Le site ne fait que le rendre lisible.
"""
import html
import re
from pathlib import Path

ROOT = Path(r"D:\Projects\gen_ai_robot_pendulum_deepseek")
DOC = ROOT / "doc" / "pendulum"
OUT = ROOT / "index.html"

DOCS = [
    ("01-requirements", "Exigences", "Ce que le robot doit faire, et comment on le prouve."),
    ("02-system", "Vue système", "Le défi physique, l'architecture et les budgets."),
    ("03-boards-interfaces", "Interconnexions", "Chaque fil, chaque broche, chaque conflit."),
    ("08-pin-allocation", "Allocation v3", "Le brochage par périphériques : encodeurs matériels, PWM, écran."),
    ("06-connections_colors", "Câblage", "Le code couleur et les harnais."),
    ("07-mb1292b-controller", "Firmware", "L'architecture logicielle, fichier par fichier."),
    ("10-test-plan", "Plan de test", "Exhaustif d'abord, fonctionnel ensuite."),
    ("11-test-environment", "Environnement de test", "Le banc, les instruments, les protocoles."),
]
SOURCES = [
    ("um2825-mb1292b", "Manuel de la carte MB1292B"),
    ("stm32wb5mmg-pinout", "Fonctions par broche du MCU"),
    ("composants", "Fiches des pièces"),
    ("campagne-zone-morte", "Campagne de mesure moteur"),
]


def slugify(text):
    t = re.sub(r"[`*_\[\]()]", "", text)
    t = t.lower()
    t = (t.replace("à", "a").replace("â", "a").replace("ä", "a")
         .replace("é", "e").replace("è", "e").replace("ê", "e").replace("ë", "e")
         .replace("î", "i").replace("ï", "i")
         .replace("ô", "o").replace("ö", "o")
         .replace("ù", "u").replace("û", "u").replace("ü", "u")
         .replace("ç", "c").replace("œ", "oe"))
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t or "section"


def inline(text, links):
    """Rend le markdown inline. `links` : fonction de reecriture des liens."""
    text = html.escape(text)
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return f"\x00{len(codes)-1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\w])_([^_\n]+)_(?![\w])", r"<em>\1</em>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

    def link(m):
        label, href = m.group(1), m.group(2)
        new = links(href)
        if new is None:
            return label
        return f'<a href="{html.escape(new)}">{label}</a>'

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", text)
    return text


def parse_frontmatter(raw):
    meta = {}
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end != -1:
            block = raw[3:end]
            for line in block.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
            raw = raw[end + 4:]
    return meta, raw.lstrip("\n")


def render_doc(raw, doc_id, links, toc):
    """Convertit un markdown en HTML. Retourne aussi les entrees de sommaire."""
    meta, body = parse_frontmatter(raw)
    lines = body.splitlines()
    out, i, n = [], 0, len(lines)

    def add_toc(level, text, anchor):
        toc.append((level, text, anchor))

    while i < n:
        line = lines[i]

        # bandeaux de separation du format texte (==== / ----)
        if re.fullmatch(r"[=\-]{3,}", line.strip()):
            i += 1
            continue

        # bloc de code
        if line.startswith("```"):
            lang = line[3:].strip()
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            src = "\n".join(buf)
            if lang.startswith("mermaid"):
                out.append(f'<div class="diagram"><pre class="mermaid">{html.escape(src)}</pre></div>')
            elif lang.startswith("html"):
                out.append(f'<div class="ok-html">{src}</div>')
            else:
                out.append(f"<pre><code>{html.escape(src)}</code></pre>")
            continue

        # titres
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            anchor = f"{doc_id}--{slugify(text)}"
            if level == 1:
                i += 1
                continue
            tag = "h3" if level == 2 else "h4"
            add_toc(level, text, anchor)
            out.append(f'<{tag} id="{anchor}">{inline(text, links)}</{tag}>')
            i += 1
            continue

        # tableau
        if line.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1]):
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append('<div class="tw"><table><thead><tr>'
                       + "".join(f"<th>{inline(h, links)}</th>" for h in header)
                       + "</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>" + "".join(f"<td>{inline(c, links)}</td>" for c in r) + "</tr>")
            out.append("</tbody></table></div>")
            continue

        # callout
        if line.startswith("> ["):
            m = re.match(r"^>\s*\[!(\w+)\]\s*(.*)$", line)
            kind = m.group(1).lower() if m else "note"
            title = (m.group(2) if m else "").strip()
            i += 1
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            body_html = inline(" ".join(x for x in buf if x.strip()), links)
            head = f'<div class="callout-title">{inline(title, links)}</div>' if title else ""
            out.append(f'<div class="callout {kind}">{head}<div>{body_html}</div></div>')
            continue

        # liste
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            tag = "ol" if ordered else "ul"
            items = []
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x, links)}</li>" for x in items) + f"</{tag}>")
            continue

        # ligne vide
        if not line.strip():
            i += 1
            continue

        # paragraphe
        buf = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|\||>\s*\[!|\s*([-*]|\d+\.)\s)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        text = " ".join(buf)
        if text.startswith("$$"):
            out.append(f'<div class="math-block">{html.escape(text)}</div>')
        else:
            out.append(f"<p>{inline(text, links)}</p>")

    return meta, "\n".join(out)


# ---------------------------------------------------------------- rendu
doc_html = {}
toc_all = []
for doc_id, title, subtitle in DOCS:
    path = DOC / f"{doc_id}.md"
    raw = path.read_text(encoding="utf-8")

    def make_links(href, _self=doc_id):
        if href.startswith("http"):
            return href
        if href.startswith("./sources/") or href.startswith("sources/"):
            stem = Path(href).stem
            return f"#src-{stem}"
        if href.startswith("./") and href.endswith(".md"):
            stem = Path(href).stem
            if stem in [d[0] for d in DOCS]:
                return f"#{stem}"
            return f"doc/pendulum/{stem}.md"
        if re.search(r"\.(txt|ioc|pptx|pdf)$", href):
            return "doc/pendulum/" + Path(href).name if not href.endswith(".pptx") else Path(href).name
        if href.startswith("#"):
            return href
        return None

    meta, body = render_doc(raw, doc_id, make_links, toc_all)
    doc_html[doc_id] = (meta, body)

src_html = {}
for sid, label in SOURCES:
    path = DOC / "sources" / f"{sid}.md"
    raw = path.read_text(encoding="utf-8")

    def src_links(href):
        if href.startswith("http"):
            return href
        if href.startswith("../") and href.endswith(".md"):
            stem = Path(href).stem
            return f"#{stem}" if stem in [d[0] for d in DOCS] else None
        if re.search(r"\.(txt|ioc)$", href):
            return "doc/pendulum/" + Path(href).name
        return None

    meta, body = render_doc(raw, f"src-{sid}", src_links, [])
    src_html[sid] = (meta, body, label)


def nav_items():
    parts = []
    parts.append('<a class="nav-top" href="#top">Accueil</a>')
    for doc_id, title, _ in DOCS:
        subs = [t for (lvl, t, a) in toc_all if a.startswith(doc_id + "--")]
        parts.append(f'<a class="nav-doc" href="#{doc_id}">{html.escape(title)}</a>')
        for s in subs:
            anchor = f"{doc_id}--{slugify(s)}"
            parts.append(f'<a class="nav-sub" href="#{anchor}">{inline(s, lambda h: None)}</a>')
    parts.append('<a class="nav-doc" href="#fichiers">Fichiers techniques</a>')
    parts.append('<a class="nav-doc" href="#sources">Sources</a>')
    return "\n".join(parts)


def sections():
    parts = []
    for doc_id, title, subtitle in DOCS:
        meta, body = doc_html[doc_id]
        parts.append(f'''
<section id="{doc_id}" class="doc">
  <div class="doc-head">
    <div class="eyebrow">{html.escape(doc_id.replace("-", " ").upper())}</div>
    <h2>{html.escape(title)}</h2>
    <p class="lede">{html.escape(subtitle)}</p>
    <a class="src-link" href="doc/pendulum/{doc_id}.md">référence : doc/pendulum/{doc_id}.md</a>
  </div>
  {body}
</section>''')
    return "\n".join(parts)


def sources_section():
    parts = ['<section id="sources" class="doc"><div class="doc-head">'
             '<div class="eyebrow">TRAÇABILITÉ</div><h2>Sources</h2>'
             '<p class="lede">Chaque affirmation technique du dossier renvoie à l\'un de ces documents, conservés dans la base.</p></div>']
    for sid, (meta, body, label) in src_html.items():
        parts.append(f'''<details class="src" id="src-{sid}">
  <summary>{html.escape(label)}</summary>
  <div class="src-body">{body}</div>
</details>''')
    parts.append("</section>")
    return "\n".join(parts)


CSS = """
*{box-sizing:border-box}
:root{
  --ink:#0b1120;--fg:#111827;--muted:#64748b;--line:#e5e7eb;--soft:#f8fafc;
  --accent:#d62828;--card:#ffffff;--radius:14px;
}
html{scroll-behavior:smooth}
body{margin:0;font:16px/1.7 "Segoe UI",system-ui,-apple-system,sans-serif;color:var(--fg);background:#fff}
a{color:#b91c1c;text-decoration:none}
a:hover{text-decoration:underline}
code{font-family:"Cascadia Code",Consolas,monospace;font-size:.86em;background:#f1f5f9;padding:.1em .35em;border-radius:5px}
pre{background:#0f172a;color:#e2e8f0;padding:18px 20px;border-radius:12px;overflow:auto;font-size:13px;line-height:1.55}
pre code{background:none;padding:0;color:inherit;font-size:13px}
.progress{position:fixed;top:0;left:0;height:3px;background:var(--accent);width:0;z-index:90}

.hero{background:linear-gradient(160deg,#0b1120 0%,#151d33 55%,#1f2937 100%);color:#fff;padding:78px 32px 64px}
.hero-in{max-width:1180px;margin:0 auto}
.kicker{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#fb7185;font-weight:700}
.hero h1{font-size:clamp(34px,5vw,60px);line-height:1.05;margin:18px 0 16px;font-weight:800;letter-spacing:-.02em}
.hero p.sub{font-size:18px;color:#cbd5e1;max-width:760px;margin:0}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:40px}
.metric{border:1px solid rgba(255,255,255,.12);border-radius:var(--radius);padding:16px 18px;background:rgba(255,255,255,.04)}
.metric .k{font-size:12px;color:#94a3b8}
.metric .v{font-size:26px;font-weight:800;margin-top:2px}
.metric .v small{font-size:13px;font-weight:600;color:#cbd5e1}
.hero-links{margin-top:30px;display:flex;gap:12px;flex-wrap:wrap}
.btn{display:inline-block;padding:10px 18px;border-radius:999px;border:1px solid rgba(255,255,255,.2);color:#fff;font-size:14px;font-weight:600}
.btn.primary{background:var(--accent);border-color:var(--accent)}
.btn:hover{text-decoration:none;background:rgba(255,255,255,.1)}
.btn.primary:hover{background:#b91c1c}

.shell{max-width:1180px;margin:0 auto;display:grid;grid-template-columns:250px 1fr;gap:48px;padding:0 32px}
nav.toc{position:sticky;top:0;align-self:start;max-height:100vh;overflow:auto;padding:34px 0;font-size:13.5px}
nav.toc a{display:block;color:#475569;padding:3px 0 3px 12px;border-left:2px solid transparent}
nav.toc a:hover{color:var(--accent);text-decoration:none}
.nav-top{font-weight:700;color:#0f172a!important}
.nav-doc{font-weight:650;color:#0f172a!important;margin-top:14px}
.nav-sub{color:#64748b!important;font-size:12.5px;padding-left:22px!important}
main{padding-bottom:120px;min-width:0}
.doc{padding:56px 0 8px;border-top:1px solid var(--line)}
.doc:first-child{border-top:none}
.doc-head{margin-bottom:26px}
.eyebrow{font-size:11.5px;letter-spacing:.16em;color:var(--accent);font-weight:700}
.doc-head h2{font-size:32px;margin:6px 0 6px;letter-spacing:-.01em}
.lede{color:var(--muted);margin:0 0 8px;font-size:15.5px}
.src-link{font-size:12px;color:#94a3b8;font-family:"Cascadia Code",Consolas,monospace}
h3{font-size:22px;margin:38px 0 12px;letter-spacing:-.01em}
h4{font-size:17px;margin:26px 0 8px;color:#1e293b}
p{margin:12px 0}
ul,ol{margin:12px 0;padding-left:22px}
li{margin:5px 0}
.tw{overflow-x:auto;margin:18px 0;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff}
th{background:#0f172a;color:#fff;text-align:left;padding:10px 12px;font-weight:600;white-space:nowrap}
td{padding:9px 12px;border-top:1px solid var(--line);vertical-align:top}
tbody tr:nth-child(even){background:var(--soft)}
.callout{border-left:4px solid #64748b;background:var(--soft);padding:14px 18px;border-radius:0 10px 10px 0;margin:18px 0}
.callout .callout-title{font-weight:700;margin-bottom:4px}
.callout.note,.callout.info{border-color:#3b82f6;background:#eff6ff}
.callout.tip,.callout.success{border-color:#16a34a;background:#f0fdf4}
.callout.warning,.callout.caution{border-color:#ea580c;background:#fff7ed}
.callout.danger,.callout.failure{border-color:#dc2626;background:#fef2f2}
.callout.important{border-color:#7c3aed;background:#f5f3ff}
.diagram{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:18px;margin:20px 0;text-align:center;overflow-x:auto}
.diagram pre.mermaid{background:none;color:#334155;padding:0;margin:0;text-align:left;font-size:12px;white-space:pre-wrap}
.ok-html{margin:20px 0;border:1px solid var(--line);border-radius:12px;background:#fff}
.ok-html .stat{color:var(--fg)}
.math-block{overflow-x:auto;padding:10px 0;font-family:"Cambria Math",Georgia,serif}
details.src{border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:12px 0;background:var(--soft)}
details.src summary{cursor:pointer;font-weight:650}
details.src[open] summary{margin-bottom:10px}
.src-body{font-size:14.5px}
.grid-dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:24px 0}
.dl{border:1px solid var(--line);border-radius:var(--radius);padding:18px;background:var(--soft)}
.dl .n{font-family:"Cascadia Code",Consolas,monospace;font-size:13px;color:#0f172a;font-weight:700}
.dl .d{font-size:13.5px;color:var(--muted);margin:6px 0 12px}
.dl a{font-weight:650;font-size:14px}
footer{background:#0b1120;color:#94a3b8;padding:40px 32px;font-size:13.5px}
footer .in{max-width:1180px;margin:0 auto;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
@media(max-width:900px){.shell{grid-template-columns:1fr;gap:0}nav.toc{position:static;max-height:none;border-bottom:1px solid var(--line);padding:20px 0}.nav-sub{display:none}main{padding-top:8px}}
"""

JS = """
const bar=document.querySelector('.progress');
addEventListener('scroll',()=>{const h=document.documentElement;const p=h.scrollTop/(h.scrollHeight-h.clientHeight);bar.style.width=(p*100)+'%';},{passive:true});
"""

MERMAID = """
<script type="module">
try{
  const m = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
  m.default.initialize({startOnLoad:false,theme:'base',themeVariables:{
    primaryColor:'#f1f5f9',primaryTextColor:'#0f172a',primaryBorderColor:'#94a3b8',
    lineColor:'#64748b',secondaryColor:'#e2e8f0',tertiaryColor:'#fff',
    fontFamily:'Segoe UI, system-ui, sans-serif',fontSize:'13px'}});
  await m.default.run({querySelector:'.mermaid'});
}catch(e){document.querySelectorAll('.mermaid').forEach(function(p){p.style.whiteSpace='pre-wrap';});}
</script>
<script type="module">
try{
  await import('https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.mjs');
}catch(e){}
</script>
"""

KATEX = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false,ignoredTags:['pre','code','script','style']});"></script>
"""

FILES = """
<section id="fichiers" class="doc">
  <div class="doc-head">
    <div class="eyebrow">ARTEFACTS</div>
    <h2>Fichiers techniques</h2>
    <p class="lede">Les documents que l'on ouvre dans un autre outil : CubeMX, PowerPoint, ou un simple éditeur.</p>
  </div>
  <div class="grid-dl">
    <div class="dl"><div class="n">04-stm32wb5m-pins-allocations.txt</div>
      <div class="d">Allocation des 24 broches, forme machine, lisible et diff-able.</div>
      <a href="doc/pendulum/04-stm32wb5m-pins-allocations.txt">Ouvrir</a></div>
    <div class="dl"><div class="n">05-stm32wb5m.ioc</div>
      <div class="d">Projet STM32CubeMX : horloges, périphériques, interruptions.</div>
      <a href="doc/pendulum/05-stm32wb5m.ioc">Télécharger</a></div>
    <div class="dl"><div class="n">ecran-robot.html</div>
      <div class="d">Référence maintenue : six états, campagne de test de 7 pages, diagramme et boutons B1/B2.</div>
      <a href="ecran-robot.html">Ouvrir</a></div>
    <div class="dl"><div class="n">animations.html</div>
      <div class="d">Archive des vingt pistes d'animation de démarrage (séries A et B).</div>
      <a href="animations.html">Ouvrir</a></div>
    <div class="dl"><div class="n">cablage_robot_pendule.pptx</div>
      <div class="d">Aide-mémoire de câblage, 12 diapositives, tableaux éditables.</div>
      <a href="cablage_robot_pendule.pptx">Télécharger</a></div>
  </div>
</section>
"""

HERO = f"""
<header class="hero" id="top">
  <div class="hero-in">
    <div class="kicker">Dossier de conception — version 1.0</div>
    <h1>Un robot qui tient<br>sur une seule ligne</h1>
    <p class="sub">Pendule inversé à deux roues, construit avec une carte MB1292B, un Motor Shield L298P,
    deux motoréducteurs Pololu et une batterie Ni-MH. Ce site rend lisible une base de connaissances
    Open Knowledge : c'est elle qui fait référence, pas cette page.</p>
    <div class="metrics">
      <div class="metric"><div class="k">Hauteur</div><div class="v">350 <small>mm</small></div></div>
      <div class="metric"><div class="k">Masse estimée</div><div class="v">1,75 <small>kg</small></div></div>
      <div class="metric"><div class="k">Boucle de commande</div><div class="v">200 <small>Hz</small></div></div>
      <div class="metric"><div class="k">Broches allouées</div><div class="v">24</div></div>
      <div class="metric"><div class="k">Pôle instable</div><div class="v">5,4 <small>rad/s</small></div></div>
    </div>
    <div class="hero-links">
      <a class="btn primary" href="#02-system">Comprendre le défi</a>
      <a class="btn" href="#03-boards-interfaces">Voir le câblage</a>
      <a class="btn" href="#10-test-plan">Lire le plan de test</a>
    </div>
  </div>
</header>
"""

page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Robot pendule inversé — dossier de conception</title>
<meta name="description" content="Visualiseur du dossier de conception d'un robot pendule inversé à deux roues : exigences, architecture, câblage, firmware et plan de test.">
<style>{CSS}</style>
{KATEX}
</head>
<body>
<div class="progress"></div>
{HERO}
<div class="shell">
  <nav class="toc">{nav_items()}</nav>
  <main>
    {sections()}
    {FILES}
    {sources_section()}
  </main>
</div>
<footer>
  <div class="in">
    <div>Robot pendule inversé — dossier documentaire 01 à 11</div>
    <div>La référence est la base Open Knowledge : <code>doc/pendulum/</code></div>
  </div>
</footer>
<script>{JS}</script>
{MERMAID}
</body>
</html>
"""

OUT.write_text(page, encoding="utf-8")
print(f"OK {OUT} ({len(page)/1024:.0f} Ko)")

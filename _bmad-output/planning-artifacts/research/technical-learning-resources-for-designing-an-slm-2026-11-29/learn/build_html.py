"""Build resource.html (one-page course) from resource.md + learn/lessons.md.

Run from anywhere:  uv run --with markdown python learn/build_html.py
"""
import html
import re
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
SRC = (RUN / "resource.md").read_text()
LESSONS_MD = (HERE / "lessons.md").read_text()
OUT = RUN / "resource.html"

MD_EXT = ["tables", "fenced_code", "md_in_html", "sane_lists"]


LIST = re.compile(r"^\s*(?:[-*]|\d+\.) ")


def md(text):
    # Python-Markdown needs a blank line before a list that follows a paragraph.
    out, prev = [], ""
    for line in text.split("\n"):
        if LIST.match(line) and prev.strip() and not LIST.match(prev) and not prev.startswith("|"):
            out.append("")
        out.append(line)
        prev = line
    return markdown.markdown("\n".join(out), extensions=MD_EXT)


# ---- parse ----
body = re.sub(r"\A---\n.*?\n---\n", "", SRC, flags=re.S)
fm = dict(re.findall(r"^(\w+): '?([^'\n]*)'?$", SRC.split("---")[1], flags=re.M))

lessons = {}
for key, text in re.findall(r"<!-- lesson: (\w+) -->\n(.*?)(?=<!-- lesson:|\Z)", LESSONS_MD, flags=re.S):
    lessons[key] = text.strip()

# source titles for citation tooltips
titles = {}
for n, sup, pub, date in re.findall(
    r"^\| \[(\d+)\] \| ([^|]*) \| \[([^\]]*)\]\([^)]*\) \| ([^|]*) \|", body, flags=re.M
):
    titles[n] = f"{pub} — {sup.strip()} ({date.strip()})"

parts = re.split(r"^## ", body, flags=re.M)
intro_md = parts[0]
sections = []  # (id, nav label, title, html, lesson_key)
for p in parts[1:]:
    title, _, rest = p.partition("\n")
    title = title.strip()
    m = re.match(r"Stage (\d)", title)
    if m:
        sid, key = f"stage-{m.group(1)}", m.group(1)
        nav = title.split("—", 1)[1].strip().split("(")[0].strip()
        nav = f"{m.group(1)}. {nav}"
    else:
        sid = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
        key = "cross" if title.startswith("Cross-stage") else None
        nav = title.split("(")[0].strip()
    sections.append((sid, nav, title, rest.strip().rstrip("-").strip(), key))


# ---- render ----
def post(h):
    h = re.sub(r"<td>\[(\d+)\]</td>", r'<td id="src-\1" class="srcnum">\1</td>', h)

    def cite(m):
        n = m.group(1)
        t = html.escape(titles.get(n, "source"), quote=True)
        return f'<a class="cite" href="#src-{n}" title="{t}">{n}</a>'

    h = re.sub(r"\[(\d{1,3})\]", cite, h)
    h = h.replace("<li>[ ] ", '<li class="task"><input type="checkbox"> ')
    h = re.sub(r"<table>", '<div class="tablewrap"><table>', h)
    h = h.replace("</table>", "</table></div>")
    return h


def lesson_card(key, sid):
    if key not in lessons:
        return ""
    return (
        f'<div class="lesson" data-lesson="{sid}"><div class="lesson-tag">Lesson</div>'
        f"{md(lessons[key])}"
        f'<button class="done-btn" data-done="{sid}">Mark lesson as done</button></div>'
    )


nav_items = ['<a href="#start" class="nav-lesson">Start: how it fits</a>']
main = [
    '<section id="start"><h2>Start here: how the factory fits together</h2>'
    + post(lesson_card("intro", "start")).replace("<h2>How the factory fits together</h2>", "")
    + "</section>"
]
for sid, nav, title, rest, key in sections:
    cls = ' class="nav-lesson"' if key else ""
    nav_items.append(f'<a href="#{sid}"{cls}>{html.escape(nav)}</a>')
    ref = post(md(rest))
    if key:
        label = "Reference notes from the research" if key != "cross" else "The details"
        inner = post(lesson_card(key, sid)) + f'<div class="ref"><div class="ref-tag">{label}</div>{ref}</div>'
    else:
        inner = ref
    main.append(f'<section id="{sid}"><h2>{html.escape(title)}</h2>{inner}</section>')

intro_html = post(md(intro_md.split("\n", 2)[-1]))
stats = (
    f'<div class="stats"><span><b>7</b> stages</span><span><b>{fm.get("sources","")}</b> sources</span>'
    f'<span><b>{fm.get("claims_verified","")}</b> claims confirmed</span>'
    f'<span><b>9</b> lessons</span><span>Researched {fm.get("created","")}</span></div>'
)

CSS = """
:root{--bg:#fbfaf7;--fg:#1f2328;--muted:#5d6670;--card:#fff;--line:#e4e1d9;--accent:#2f6f5e;--accent-soft:#e6f1ed;--cite:#8a5a00;--code:#f3f1ec}
@media (prefers-color-scheme:dark){:root{--bg:#15171a;--fg:#e6e6e3;--muted:#a0a6ad;--card:#1d2024;--line:#30343a;--accent:#7cc4ad;--accent-soft:#1f2e2a;--cite:#e0b15a;--code:#25292e}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}
.layout{display:grid;grid-template-columns:260px minmax(0,1fr);max-width:1180px;margin:0 auto}
nav{position:sticky;top:0;height:100vh;overflow:auto;padding:28px 18px;border-right:1px solid var(--line)}
nav .brand{font-weight:700;font-size:15px;margin-bottom:4px}
nav .prog{font-size:13px;color:var(--muted);margin:10px 0 4px}
nav .bar{height:6px;background:var(--line);border-radius:3px;overflow:hidden;margin-bottom:18px}
nav .bar i{display:block;height:100%;width:0;background:var(--accent);transition:width .3s}
nav a{display:block;padding:5px 10px;border-radius:6px;color:var(--muted);text-decoration:none;font-size:14px}
nav a:hover{background:var(--accent-soft);color:var(--fg)}
nav a.active{background:var(--accent-soft);color:var(--accent);font-weight:600}
nav a.nav-lesson::after{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;margin-left:7px;border:1.5px solid var(--muted);vertical-align:middle}
nav a.nav-lesson.done::after{background:var(--accent);border-color:var(--accent)}
main{padding:36px 48px 120px;min-width:0}
header h1{font-size:32px;line-height:1.2;margin:0 0 12px;letter-spacing:-.01em}
.stats{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--muted);font-size:14px;margin:14px 0 8px}
.stats b{color:var(--fg)}
section{margin-top:56px}
h2{font-size:25px;line-height:1.25;margin:0 0 18px;padding-bottom:10px;border-bottom:2px solid var(--line)}
h3{font-size:19px;margin:28px 0 10px}
.lesson{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:8px 28px 22px;margin:0 0 28px}
.lesson h3:first-of-type{margin-top:14px}
.lesson-tag,.ref-tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);margin-top:16px}
.ref-tag{color:var(--muted)}
.ref{padding:0 4px}
details{background:var(--accent-soft);border-radius:8px;padding:10px 14px;margin:10px 0}
details summary{cursor:pointer;font-weight:600}
details[open] summary{margin-bottom:6px}
.done-btn{margin-top:16px;font:inherit;font-size:14px;padding:7px 14px;border-radius:7px;border:1px solid var(--accent);background:transparent;color:var(--accent);cursor:pointer}
.done-btn.is-done{background:var(--accent);color:var(--bg)}
a{color:var(--accent)}
a.cite{font-size:.72em;vertical-align:super;line-height:0;color:var(--cite);text-decoration:none;padding:0 1px}
a.cite::before{content:"["}a.cite::after{content:"]"}
code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.88em}
pre{background:var(--code);padding:14px 16px;border-radius:8px;overflow:auto;font-size:13.5px;line-height:1.5}
pre code{background:none;padding:0}
.tablewrap{overflow-x:auto;margin:12px 0}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{font-weight:600;color:var(--muted);font-size:13px}
td.srcnum{font-weight:700;color:var(--cite)}
td.srcnum:target,tr:target{background:var(--accent-soft)}
li.task{list-style:none;margin-left:-1.3em}
li.task input{margin-right:8px;accent-color:var(--accent);transform:translateY(1px)}
em{color:var(--muted)}
.menu{display:none}
@media (max-width:860px){.layout{display:block}nav{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}main{padding:24px 18px 80px}}
"""

JS = """
const K='slm-factory-course-v1';const st=JSON.parse(localStorage.getItem(K)||'{}');const save=()=>localStorage.setItem(K,JSON.stringify(st));
document.querySelectorAll('section').forEach(s=>s.querySelectorAll('li.task input').forEach((c,i)=>{const k=s.id+':'+i;c.checked=!!st[k];c.onchange=()=>{st[k]=c.checked;save()}}));
const btns=[...document.querySelectorAll('.done-btn')];
function paint(){let n=0;btns.forEach(b=>{const d=!!st['done:'+b.dataset.done];if(d)n++;b.classList.toggle('is-done',d);b.textContent=d?'Lesson done ✓':'Mark lesson as done';const a=document.querySelector('nav a[href="#'+b.dataset.done+'"]');if(a)a.classList.toggle('done',d)});
document.querySelector('.bar i').style.width=(100*n/btns.length)+'%';document.querySelector('.prog').textContent=n+' of '+btns.length+' lessons done'}
btns.forEach(b=>b.onclick=()=>{st['done:'+b.dataset.done]=!st['done:'+b.dataset.done];save();paint()});paint();
const links=[...document.querySelectorAll('nav a')];const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){links.forEach(l=>l.classList.toggle('active',l.getAttribute('href')==='#'+e.target.id))}}),{rootMargin:'-10% 0px -80% 0px'});
document.querySelectorAll('section').forEach(s=>io.observe(s));
"""

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SLM support-bot factory: the course</title><style>{CSS}</style></head><body>
<div class="layout"><nav><div class="brand">SLM factory course</div><div class="prog"></div><div class="bar"><i></i></div>{''.join(nav_items)}</nav>
<main><header><h1>Designing an SLM support-bot factory: learn every stage in one place</h1>{intro_html}{stats}</header>
{''.join(main)}</main></div><script>{JS}</script></body></html>"""

OUT.write_text(page)
print(f"wrote {OUT} ({len(page)//1024} KB)")

#!/usr/bin/env python3
"""从 manifest 生成自包含的画廊/启动大厅 HTML（无外链、无依赖）。

用法:
  python make_gallery.py gallery.json -o hub.html

manifest 结构（均为相对站点根的路径；可选字段可省略）:
{
  "title": "我的场景馆", "kicker": "LOCAL SHOWCASE", "tagline": "一句介绍",
  "status": "本地启动器运行中", "lang": "zh-CN",
  "sections": [
    {"title": "作品", "subtitle": "WORKS", "kind": "cards", "columns": 3,
     "cards": [{"badge": "01", "title": "...", "subtitle": "English",
                "desc": "...", "href": "scenes/a/index.html", "cover": "covers/a.jpg",
                "tags": ["Three.js"], "cta": "进入场景"}]},
    {"title": "成片", "subtitle": "FILM", "kind": "film",
     "film": {"title": "...", "desc": "...", "video": "film.mp4", "poster": "poster.jpg",
              "buttons": [{"label": "720p 下载", "href": "film_720.mp4"}]}},
    {"title": "更多", "subtitle": "MORE", "kind": "links", "columns": 3,
     "cards": [{"title": "...", "href": "...", "desc": "..."}]}
  ],
  "footer": "底部说明"
}
"""
import argparse
import html
import json
from pathlib import Path

CSS = """
:root{--bg:#0c0908;--ink:#efe4d2;--dim:#a99a85;--gold:#d9b47a;--gold2:#f0d4a4;--line:rgba(217,180,122,.20);--card:rgba(255,244,225,.035)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC","Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}
body{min-height:100vh;background:radial-gradient(1200px 620px at 78% -10%,rgba(240,170,120,.16),transparent 62%),radial-gradient(900px 520px at -5% 24%,rgba(217,180,122,.09),transparent 60%),radial-gradient(900px 700px at 50% 115%,rgba(120,80,120,.12),transparent 60%),var(--bg);padding:52px 22px 60px}
.wrap{max-width:1260px;margin:0 auto}
.kicker{letter-spacing:.42em;font-size:12px;color:var(--gold);opacity:.92;text-transform:uppercase}
h1{font-family:"Songti SC","STSong","SimSun",Georgia,serif;font-weight:400;font-size:clamp(34px,5vw,58px);letter-spacing:.14em;color:var(--gold2);margin:16px 0 10px;text-shadow:0 0 34px rgba(240,190,120,.22)}
.sub{color:var(--dim);font-size:15px;line-height:1.8;letter-spacing:.02em}
.status{display:inline-flex;align-items:center;gap:8px;margin-top:16px;font-size:12.5px;color:var(--dim);border:1px solid var(--line);border-radius:99px;padding:6px 14px;background:rgba(0,0,0,.22)}
.dot{width:7px;height:7px;border-radius:50%;background:#8fd19e;box-shadow:0 0 10px #8fd19e}
h2{font-family:"Songti SC","STSong","SimSun",Georgia,serif;font-weight:400;font-size:22px;letter-spacing:.16em;color:var(--gold2);margin:46px 0 18px;display:flex;align-items:center;gap:14px}
h2 small{font-family:"Segoe UI",sans-serif;font-size:11px;letter-spacing:.28em;color:var(--dim);font-weight:400}
h2::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--line),transparent)}
.grid{display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:22px}
@media (max-width:980px){.grid{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.grid{grid-template-columns:1fr}}
.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;transition:transform .28s cubic-bezier(.2,.7,.2,1),border-color .28s,box-shadow .28s;box-shadow:0 18px 46px rgba(0,0,0,.35)}
.card:hover{transform:translateY(-6px);border-color:rgba(240,204,150,.55);box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 44px rgba(240,180,110,.10)}
.cover{aspect-ratio:16/9;overflow:hidden;background:#17120e;position:relative}
.cover img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .6s cubic-bezier(.2,.7,.2,1);filter:saturate(1.04)}
.card:hover .cover img{transform:scale(1.045)}
.cover::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 58%,rgba(12,9,8,.55))}
.badge{position:absolute;left:14px;top:14px;z-index:2;font-size:11px;letter-spacing:.2em;color:#ffe9c8;background:rgba(20,12,8,.62);border:1px solid rgba(240,204,150,.4);border-radius:99px;padding:5px 10px;backdrop-filter:blur(6px)}
.body{padding:18px 20px 20px;display:flex;flex-direction:column;gap:10px;flex:1}
.t{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
.t b{font-family:"Songti SC","STSong","SimSun",Georgia,serif;font-weight:400;font-size:25px;letter-spacing:.10em;color:#fff1da}
.t em{font-family:Georgia,serif;font-style:italic;color:var(--dim);font-size:12.5px;letter-spacing:.04em;white-space:nowrap}
.desc{font-size:13.5px;line-height:1.85;color:#cfc2ae}
.tags{display:flex;flex-wrap:wrap;gap:7px;margin-top:2px}
.tags span{font-size:11px;color:#d8c6aa;border:1px solid rgba(217,180,122,.25);border-radius:6px;padding:3px 8px;background:rgba(0,0,0,.16)}
.go{margin-top:auto;padding-top:12px;display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(217,180,122,.12);font-size:12.5px;color:var(--gold)}
.go .arrow{letter-spacing:.24em;font-size:11px}
.card.small .cover{display:none}
.card.small .t b{font-size:20px}
.card.small .desc{font-size:12.5px}
.film{display:grid;grid-template-columns:1.15fr .85fr;gap:22px;align-items:stretch;border:1px solid var(--line);border-radius:16px;padding:18px;background:linear-gradient(135deg,rgba(255,240,215,.05),rgba(0,0,0,.18))}
@media (max-width:860px){.film{grid-template-columns:1fr}}
.film video{width:100%;height:100%;border-radius:12px;background:#000;aspect-ratio:16/9;display:block;object-fit:cover}
.film .fbody{display:flex;flex-direction:column;justify-content:center;gap:12px;padding:6px 8px}
.film h3{font-family:"Songti SC","STSong","SimSun",Georgia,serif;font-weight:400;font-size:30px;letter-spacing:.12em;color:var(--gold2)}
.film p{font-size:13.5px;line-height:1.9;color:#cfc2ae}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:4px}
.btn{display:inline-flex;align-items:center;gap:8px;text-decoration:none;color:#ffe9c8;font-size:13px;border:1px solid rgba(240,204,150,.42);border-radius:10px;padding:9px 14px;background:rgba(217,180,122,.10);transition:background .2s,border-color .2s}
.btn:hover{background:rgba(217,180,122,.22);border-color:rgba(240,204,150,.8)}
.note{margin-top:34px;border:1px dashed rgba(217,180,122,.26);border-radius:14px;padding:18px 20px;font-size:13px;line-height:1.95;color:var(--dim);background:rgba(0,0,0,.16)}
footer{margin-top:36px;color:#7d715f;font-size:12px;line-height:1.9;letter-spacing:.03em;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
"""


def e(v):
    return html.escape(str(v or ""), quote=True)


def asset(path):
    """manifest 里的相对路径原样输出（保持相对站点根或 hub 的路径约定）。"""
    return e(path)


def card_html(c, small=False):
    cls = "card small" if small else "card"
    cover = ""
    if c.get("cover"):
        badge = f'<span class="badge">{e(c["badge"])}</span>' if c.get("badge") else ""
        cover = f'<div class="cover"><img src="{asset(c["cover"])}" alt="{e(c["title"])}" loading="lazy">{badge}</div>'
    elif c.get("badge") and not small:
        cover = f'<div class="cover"><span class="badge">{e(c["badge"])}</span></div>'
    tags = ""
    if c.get("tags"):
        tags = '<div class="tags">' + "".join(f"<span>{e(t)}</span>" for t in c["tags"]) + "</div>"
    title = f'<div class="t"><b>{e(c.get("title", ""))}</b>'
    if c.get("subtitle"):
        title += f'<em>{e(c["subtitle"])}</em>'
    title += "</div>"
    desc = f'<p class="desc">{e(c.get("desc", ""))}</p>' if c.get("desc") else ""
    go = ""
    if c.get("href"):
        go = f'<div class="go"><span>{e(c.get("cta", "进入 →"))}</span><span class="arrow">OPEN →</span></div>'
        return f'<a class="{cls}" href="{asset(c["href"])}">{cover}<div class="body">{title}{desc}{tags}{go}</div></a>'
    return f'<div class="{cls}">{cover}<div class="body">{title}{desc}{tags}</div></div>'


def film_html(f):
    video = ""
    if f.get("video"):
        poster = f' poster="{asset(f["poster"])}"' if f.get("poster") else ""
        video = f'<video controls preload="metadata"{poster} src="{asset(f["video"])}"></video>'
    buttons = ""
    if f.get("buttons"):
        btns = "".join(
            f'<a class="btn" href="{asset(b["href"])}">{e(b.get("label", "打开"))}</a>'
            for b in f["buttons"] if b.get("href")
        )
        buttons = f'<div class="btns">{btns}</div>'
    note = f'<p style="font-size:12px;color:var(--dim)">{e(f["note"])}</p>' if f.get("note") else ""
    sub = f'<div style="font-family:Georgia,serif;font-style:italic;color:var(--dim);font-size:12.5px">{e(f.get("subtitle",""))}</div>' if f.get("subtitle") else ""
    return (
        f'<div class="film">{video}<div class="fbody"><h3>{e(f.get("title",""))}</h3>{sub}'
        f'<p>{e(f.get("desc",""))}</p>{buttons}{note}</div></div>'
    )


def build(manifest):
    lang = manifest.get("lang", "zh-CN")
    title = manifest.get("title", "3D 场景馆")
    out = []
    out.append(f'<!DOCTYPE html><html lang="{e(lang)}"><head><meta charset="utf-8">')
    out.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    out.append(f"<title>{e(title)}</title><style>{CSS}</style></head><body><div class=\"wrap\">")
    out.append(f'<div class="kicker">{e(manifest.get("kicker", "LOCAL SHOWCASE"))}</div>')
    out.append(f"<h1>{e(title)}</h1>")
    if manifest.get("tagline"):
        out.append(f'<p class="sub">{e(manifest["tagline"])}</p>')
    if manifest.get("status"):
        out.append(f'<div class="status"><span class="dot"></span>{e(manifest["status"])}</div>')
    for sec in manifest.get("sections", []):
        kind = sec.get("kind", "cards")
        cols = int(sec.get("columns", 3))
        sub = f'<small>{e(sec.get("subtitle", ""))}</small>' if sec.get("subtitle") else ""
        out.append(f'<h2>{e(sec.get("title", ""))}{sub}</h2>')
        if kind == "film":
            films = sec.get("films") or ([sec["film"]] if sec.get("film") else [])
            out.append("".join(film_html(f) for f in films))
        else:
            small = kind == "links"
            header = f'<div class="grid" style="--cols:{cols}">'
            cards = "".join(card_html(c, small) for c in sec.get("cards", []))
            out.append(header + cards + "</div>")
    note = manifest.get("note")
    if note:
        out.append(f'<div class="note">{e(note)}</div>')
    footer = manifest.get("footer")
    if footer:
        out.append(f"<footer><span>{e(footer)}</span></footer>")
    out.append("</div></body></html>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Generate a self-contained gallery hub page")
    ap.add_argument("manifest")
    ap.add_argument("-o", "--out", default="hub.html")
    args = ap.parse_args()
    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    html_text = build(data)
    Path(args.out).write_text(html_text, encoding="utf-8")
    print(f"wrote {args.out} ({len(html_text)} chars)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate custom animated SVG graphics (dark + light variants) from data/github.json and data/logos.json.

Output is GitHub-README safe: pure SVG with SMIL/CSS animation, no scripts, no external requests.
"""
from __future__ import annotations

import json
from datetime import datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "github.json").read_text(encoding="utf-8"))
LOGOS = json.loads((ROOT / "data" / "logos.json").read_text(encoding="utf-8"))
THEMES = {
    "dark": dict(bg="#0B1018", surface="#111A26", surface2="#172638", accent="#38BDF8", accent2="#818CF8", text="#F1F5F9", muted="#94A3B8", border="#273549"),
    "light": dict(bg="#F6F8FB", surface="#FFFFFF", surface2="#EAF0F7", accent="#0369A1", accent2="#4F46E5", text="#0F172A", muted="#475569", border="#D3DCE8"),
}
FONT = "font-family=\"'Segoe UI',Inter,Arial,sans-serif\""
MONO = "font-family=\"'JetBrains Mono',Consolas,monospace\""


def write(rel: str, theme: str, svg: str) -> None:
    p = ROOT / "assets" / rel.replace("{t}", theme)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg, encoding="utf-8")


def banner(t: dict) -> str:
    import math
    layers = [(560, 3), (680, 5), (800, 6), (920, 5), (1040, 3)]
    nodes, lines, packets = [], [], []
    pts = []
    for x, n in layers:
        pts.append([(x, 60 + (i + 0.5) * (200 / n)) for i in range(n)])
    for li in range(len(pts) - 1):
        for a in pts[li]:
            for b in pts[li + 1]:
                lines.append(f'<line x1="{a[0]}" y1="{a[1]:.0f}" x2="{b[0]}" y2="{b[1]:.0f}" stroke="{t["border"]}" stroke-width="1"/>')
                if len(packets) < 14 and (len(lines) % 6 == 0):
                    i = len(packets)
                    packets.append(f'<circle r="3" fill="{t["accent"]}"><animateMotion dur="{2.2 + (i % 4) * 0.5}s" begin="{(i % 6) * 0.4}s" repeatCount="indefinite" path="M{a[0]},{a[1]:.0f} L{b[0]},{b[1]:.0f}"/></circle>')
    for li, layer in enumerate(pts):
        for x, y in layer:
            nodes.append(f'<circle cx="{x}" cy="{y:.0f}" r="7" fill="{t["surface2"]}" stroke="{t["accent2"] if li == 2 else t["accent"]}" stroke-width="1.5"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-label="Prasad Gugulothu, Generative AI and Python Engineer">
<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{t["border"]}" stroke-width="0.5" opacity="0.6"/></pattern></defs>
<rect width="1200" height="320" rx="16" fill="{t["bg"]}"/><rect width="1200" height="320" rx="16" fill="url(#g)"/>
<rect x="0.5" y="0.5" width="1199" height="319" rx="16" fill="none" stroke="{t["border"]}"/>
{''.join(lines)}{''.join(nodes)}{''.join(packets)}
<text x="56" y="62" {MONO} font-size="14" letter-spacing="2" fill="{t["accent"]}">PYTHON DEVELOPER | GENERATIVE AI &amp; AUTOMATION</text>
<text x="56" y="130" {FONT} font-size="54" font-weight="700" fill="{t["text"]}">Prasad Gugulothu<animate attributeName="opacity" from="0" to="1" dur="1s" fill="freeze"/></text>
<text x="56" y="176" {FONT} font-size="24" fill="{t["accent"]}">Generative AI &amp; Python Engineer</text>
<text x="56" y="214" {FONT} font-size="16" fill="{t["muted"]}">LLMs · RAG · Agentic AI · Computer Vision · Automation</text>
<text x="56" y="262" {MONO} font-size="13" fill="{t["muted"]}">Hyderabad, India · Nice Digitals<tspan fill="{t["accent"]}" opacity="1"> ▍<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
<text x="1150" y="300" {MONO} font-size="10" text-anchor="end" fill="{t["muted"]}">conceptual neural network illustration</text>
</svg>'''


def stat_card(t: dict) -> str:
    u = DATA.get("user") or {}
    c = DATA.get("contributions") or {}
    items = [
        ("Public repos", u.get("publicRepos")), ("Followers", u.get("followers")), ("Stars", DATA.get("stars")),
        ("Pull requests", DATA.get("pullRequests")), ("Contributions (12 mo)", c.get("total")),
    ]
    cells = []
    for i, (label, val) in enumerate(items):
        x = 24 + i * 188
        shown = "n/a" if val is None else str(val)
        cells.append(f'<g transform="translate({x},0)"><rect y="56" width="172" height="78" rx="10" fill="{t["surface2"]}" stroke="{t["border"]}"/><text x="16" y="96" {MONO} font-size="28" font-weight="700" fill="{t["accent"]}">{shown}<animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="{i*0.15}s" fill="freeze"/></text><text x="16" y="120" {FONT} font-size="13" fill="{t["muted"]}">{escape(label)}</text></g>')
    ts = DATA.get("generatedAt") or "unavailable"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="980" height="190" viewBox="0 0 980 190" role="img" aria-label="GitHub statistics for PRASAD966">
<rect width="980" height="190" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/>
<text x="24" y="36" {FONT} font-size="18" font-weight="600" fill="{t["text"]}">GitHub statistics · public data</text>
{''.join(cells)}
<text x="24" y="168" {MONO} font-size="11" fill="{t["muted"]}">Source: GitHub API · last successful update {escape(ts)} · scheduled refresh, not real-time</text>
</svg>'''


def languages(t: dict) -> str:
    langs = (DATA.get("languages") or [])[:6]
    total = sum(l["bytes"] for l in langs) or 1
    colors = [t["accent"], t["accent2"], "#3FB950", "#F59E0B", "#F472B6", "#2DD4BF"]
    rows = []
    for i, l in enumerate(langs):
        pct = l["bytes"] / total * 100
        y = 62 + i * 30
        w = 380 * pct / 100
        rows.append(f'<text x="24" y="{y+12}" {FONT} font-size="13" fill="{t["text"]}">{escape(l["name"])}</text><rect x="130" y="{y}" width="380" height="14" rx="7" fill="{t["surface2"]}"/><rect x="130" y="{y}" width="{w:.1f}" height="14" rx="7" fill="{colors[i]}"><animate attributeName="width" from="0" to="{w:.1f}" dur="1s" begin="{i*0.12}s" fill="freeze"/></rect><text x="522" y="{y+12}" {MONO} font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>')
    body = "".join(rows) if langs else f'<text x="24" y="80" {FONT} fill="{t["muted"]}">Language data unavailable</text>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="260" viewBox="0 0 600 260" role="img" aria-label="Language share in public repositories">
<rect width="600" height="260" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/>
<text x="24" y="34" {FONT} font-size="18" font-weight="600" fill="{t["text"]}">Languages in public repositories</text>
{body}
<text x="24" y="246" {MONO} font-size="10.5" fill="{t["muted"]}">Share of repo code bytes. Not a measure of personal proficiency.</text>
</svg>'''


def heatmap(t: dict) -> str:
    c = DATA.get("contributions")
    if not c:
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="980" height="120"><rect width="980" height="120" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/><text x="24" y="64" {FONT} fill="{t["muted"]}">Contribution calendar unavailable</text></svg>'
    days = c["days"]
    first = datetime.fromisoformat(days[0]["date"]).isoweekday() % 7
    mx = max(1, max(d["count"] for d in days))
    cells = []
    for i, d in enumerate(days):
        idx = i + first
        col, row = divmod(idx, 7)
        lvl = 0 if d["count"] == 0 else min(4, -(-d["count"] * 4 // mx))
        op = [0, 0.3, 0.55, 0.8, 1][lvl]
        fill = t["surface2"] if lvl == 0 else t["accent"]
        cells.append(f'<rect x="{24+col*16}" y="{56+row*16}" width="12" height="12" rx="3" fill="{fill}" opacity="{op if lvl else 1}"><title>{d["count"]} on {d["date"]}</title></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="190" viewBox="0 0 900 190" role="img" aria-label="Contribution heatmap, {c["total"]} contributions in the last year">
<rect width="900" height="190" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/>
<text x="24" y="34" {FONT} font-size="18" font-weight="600" fill="{t["text"]}">Contributions · last 12 months ({c["total"]})</text>
{''.join(cells)}
<text x="24" y="182" {MONO} font-size="10.5" fill="{t["muted"]}">Real GitHub contribution calendar. Private work is not shown.</text>
</svg>'''


GROUPS = [
    ("Languages", ["python", "javascript", "mysql"]),
    ("GenAI & ML", ["pytorch", "huggingface", "langchain", "langgraph", "opencv", "onnx", "pandas", "numpy"]),
    ("Backend & Automation", ["flask", "socketio", "gunicorn", "n8n", "selenium"]),
    ("Infra & Tools", ["linux", "docker", "git", "github", "nginx"]),
]


def tech(t: dict) -> str:
    out, y = [], 40
    for name, keys in GROUPS:
        out.append(f'<text x="24" y="{y}" {MONO} font-size="12" letter-spacing="1.5" fill="{t["accent"]}">{escape(name.upper())}</text>')
        for i, k in enumerate(keys):
            l = LOGOS.get(k)
            if not l:
                continue
            x = 24 + i * 112
            out.append(f'<g transform="translate({x},{y+10})"><rect width="100" height="44" rx="10" fill="{t["surface2"]}" stroke="{t["border"]}"/><g transform="translate(10,10) scale(1)"><path d="{l["path"]}" fill="{t["text"]}"/></g><text x="40" y="27" {FONT} font-size="11" fill="{t["text"]}">{escape({"Hugging Face": "HF", "Socket.io": "Socket.io"}.get(l["title"], l["title"])[:11])}</text></g>')
        y += 80
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="980" height="{y+4}" viewBox="0 0 980 {y+4}" role="img" aria-label="Technology ecosystem">
<rect width="980" height="{y+4}" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/>{''.join(out)}</svg>'''


def project_card(name: str, tag: str, line: str, accent_key: str, t: dict, flagship=False) -> str:
    w, h = (980, 140) if flagship else (480, 130)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(name)}: {escape(tag)}">
<rect width="{w}" height="{h}" rx="14" fill="{t["surface"]}" stroke="{t[accent_key]}"/>
<rect x="0" y="0" width="6" height="{h}" rx="3" fill="{t[accent_key]}"/>
<text x="28" y="34" {MONO} font-size="11" letter-spacing="1.5" fill="{t[accent_key]}">{'FLAGSHIP · ' if flagship else ''}{escape(tag.upper())}</text>
<text x="28" y="72" {FONT} font-size="{30 if flagship else 24}" font-weight="700" fill="{t["text"]}">{escape(name)}</text>
<text x="28" y="{h-28}" {FONT} font-size="13" fill="{t["muted"]}">{escape(line)}</text>
</svg>'''


def main() -> None:
    for name, t in THEMES.items():
        write("banners/header-{t}.svg", name, banner(t))
        write("analytics/stats-{t}.svg", name, stat_card(t))
        write("analytics/languages-{t}.svg", name, languages(t))
        write("analytics/heatmap-{t}.svg", name, heatmap(t))
        write("icons/tech-{t}.svg", name, tech(t))
        write("projects/aivastra-{t}.svg", name, project_card("Aivastra", "AI Virtual Try-On & Catalogue Generation", "ComfyUI · diffusion models · LoRA/PEFT · PyTorch · OpenPose · Flask · RunPod GPU inference", "accent", t, True))
        write("projects/rankplex-{t}.svg", name, project_card("RankPlex", "SEO Automation SaaS", "Playwright · Selenium · Flask-SocketIO · MySQL · Linux", "accent2", t))
        write("projects/agents-{t}.svg", name, project_card("AI Chatbots & Agents", "LLM · RAG · Agentic AI", "n8n · LangGraph · LangChain · FAISS · webhooks", "accent", t))
    print("svg assets generated")


if __name__ == "__main__":
    main()

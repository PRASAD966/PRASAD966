"""Engineering Intelligence brand: shared tokens and the animated inference-core banner (SMIL, GitHub-safe)."""
from __future__ import annotations

import math
from html import escape

THEMES = {
    "dark": dict(bg="#080D15", deep="#060A10", surface="#111E2C", surface2="#142334", interactive="#16364B", accent="#7DD3FC", accent2="#38BDF8", text="#F1F5F9", muted="#94A3B8", faint="#64748B", border="#26354A"),
    "light": dict(bg="#F4F7FB", deep="#E9EFF6", surface="#FFFFFF", surface2="#EAF0F7", interactive="#DBEAFE", accent="#0369A1", accent2="#0284C7", text="#0F172A", muted="#475569", faint="#56677D", border="#D3DCE8"),
}
FONT = "font-family=\"'Space Grotesk','Segoe UI',Inter,Arial,sans-serif\""
BODY = "font-family=\"Inter,'Segoe UI',Arial,sans-serif\""
MONO = "font-family=\"'JetBrains Mono',Consolas,monospace\""

# Conceptual labels (shortened for the banner). Mirrors the portfolio inference core.
MODES = [
    dict(tab="AIVASTRA", core=("GENERATIVE", "AI"), inp=["Product Image", "Reference Image", "Gen. Request"], proc=["Computer Vision", "ComfyUI Workflow", "Diffusion Models", "GPU Inference"], out=["Virtual Try-On", "Catalogue Gen.", "Generated Images"]),
    dict(tab="RANKPLEX", core=("AUTOMATION", "ENGINE"), inp=["Keyword Input", "Search Request", "Analysis Job"], proc=["Browser Automation", "Workers", "Data Processing", "Database"], out=["Rank Tracking", "Keyword Analytics", "Real-Time Reports"]),
    dict(tab="AI AGENTS", core=("AGENTIC", "AI"), inp=["User Query", "Documents", "Tool Request"], proc=["Embedding", "Vector Retrieval", "Context Select", "LLM Processing"], out=["Semantic Search", "Grounded Answers", "Automation"]),
]
CORE = (900, 215)
POS = {"in": [(690, 135), (690, 215), (690, 295)], "p": [(815, 130), (985, 130), (985, 300), (815, 300)], "out": [(1118, 165), (1118, 215), (1118, 265)]}
NW, NH = 108, 24


def _cycle(i: int, n: int = 3, dur: int = 18) -> str:
    s = i / n
    if i == 0:
        kt, vals = [0, 1 / n - 0.03, 1 / n, 1], [1, 1, 0, 0]
    else:
        kt, vals = [0, s, s + 0.03, s + 1 / n - 0.03, s + 1 / n, 1], [0, 0, 1, 1, 0, 0]
    return f'<animate attributeName="opacity" values="{";".join(map(str, vals))}" keyTimes="{";".join(f"{k:.3f}" for k in kt)}" dur="{dur}s" repeatCount="indefinite"/>'


def _path(a, b, arc=False):
    if arc:
        r = math.hypot(a[0] - CORE[0], a[1] - CORE[1])
        return f"M{a[0]},{a[1]} A{r:.1f},{r:.1f} 0 0 1 {b[0]},{b[1]}"
    mx = (a[0] + b[0]) / 2
    return f"M{a[0]},{a[1]} C{mx},{a[1]} {mx},{b[1]} {b[0]},{b[1]}"


def _node(t, p, label, accent=False):
    x, y = p[0] - NW / 2, p[1] - NH / 2
    return (f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="3" fill="{t["surface"]}" stroke="{t["border"]}"/>'
            f'<rect x="{x}" y="{y}" width="3" height="{NH}" fill="{t["accent"] if accent else t["accent2"]}"/>'
            f'<text x="{p[0]+1}" y="{p[1]+3.5}" text-anchor="middle" {BODY} font-size="10" font-weight="500" fill="{t["text"]}">{escape(label)}</text>')


def _mode(t, m, i) -> str:
    edges = [(POS["in"][k], POS["p"][0], False) for k in range(3)] + [(POS["p"][0], POS["p"][1], True), (POS["p"][1], POS["p"][2], True), (POS["p"][2], POS["p"][3], True), (POS["p"][3], CORE, False)] + [(CORE, POS["out"][k], False) for k in range(3)]
    paths = [_path(a, b, arc) for a, b, arc in edges]
    lines = "".join(f'<path d="{d}" fill="none" stroke="{t["accent2"]}" stroke-opacity="0.75" stroke-width="1.6"/>' for d in paths)
    pk = "".join(f'<circle r="2.8" fill="{t["accent"]}"><animateMotion dur="{2.2 + (j % 4) * 0.45:.2f}s" begin="{(j % 5) * 0.3}s" repeatCount="indefinite" path="{d}"/></circle>' for j, d in enumerate(paths))
    nodes = "".join(_node(t, POS["in"][k], m["inp"][k]) for k in range(3)) + "".join(_node(t, POS["p"][k], m["proc"][k], True) for k in range(4)) + "".join(_node(t, POS["out"][k], m["out"][k]) for k in range(3))
    core = (f'<circle cx="{CORE[0]}" cy="{CORE[1]}" r="38" fill="{t["deep"]}" stroke="{t["accent"]}" stroke-width="1.6"/>'
            f'<text x="{CORE[0]}" y="{CORE[1]-2}" text-anchor="middle" {MONO} font-size="8.5" font-weight="700" letter-spacing="0.8" fill="{t["accent"]}">{m["core"][0]}</text>'
            f'<text x="{CORE[0]}" y="{CORE[1]+11}" text-anchor="middle" {MONO} font-size="8.5" font-weight="700" letter-spacing="0.8" fill="{t["text"]}">{m["core"][1]}</text>')
    tab = f'<text x="690" y="352" {MONO} font-size="11" letter-spacing="2" fill="{t["accent"]}">{m["tab"]}</text>'
    return f'<g opacity="{1 if i == 0 else 0}">{_cycle(i)}{lines}{pk}{nodes}{core}{tab}</g>'


def banner(t: dict) -> str:
    rings = "".join(f'<circle cx="{CORE[0]}" cy="{CORE[1]}" r="{r}" fill="none" stroke="{t["border"]}" stroke-opacity="{o}" {extra}/>' for r, o, extra in [(62, 0.7, ""), (110, 0.6, 'stroke-dasharray="3 7"'), (156, 0.5, "")])
    ticks = f'<circle cx="{CORE[0]}" cy="{CORE[1]}" r="166" fill="none" stroke="{t["faint"]}" stroke-opacity="0.5" stroke-width="5" stroke-dasharray="1 13"><animateTransform attributeName="transform" type="rotate" from="0 {CORE[0]} {CORE[1]}" to="-360 {CORE[0]} {CORE[1]}" dur="120s" repeatCount="indefinite"/></circle>'
    pulse = f'<circle cx="{CORE[0]}" cy="{CORE[1]}" r="44" fill="{t["accent"]}" opacity="0.08"><animate attributeName="r" values="42;56;42" dur="3.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.14;0.02;0.14" dur="3.2s" repeatCount="indefinite"/></circle>'
    modes = "".join(_mode(t, m, i) for i, m in enumerate(MODES))
    grid = f'<pattern id="g" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="{t["border"]}" stroke-width="0.5" opacity="0.5"/></pattern>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" viewBox="0 0 1200 400" role="img" aria-label="Prasad Gugulothu: Engineering Intelligence. Generative AI and Python Engineer. Animated conceptual inference network cycling through Aivastra, RankPlex and AI Agents.">
<defs>{grid}</defs>
<rect width="1200" height="400" rx="4" fill="{t["bg"]}"/><rect width="1200" height="400" fill="url(#g)"/>
<rect x="0.5" y="0.5" width="1199" height="399" rx="4" fill="none" stroke="{t["border"]}"/>
{rings}{ticks}{pulse}{modes}
<text x="56" y="74" {MONO} font-size="12" letter-spacing="2.4" fill="{t["accent"]}">PRASAD GUGULOTHU / AI ENGINEERING</text>
<text x="52" y="168" {FONT} font-size="88" font-weight="600" letter-spacing="-3.5" fill="{t["text"]}">Engineering</text>
<text x="52" y="252" {FONT} font-size="88" font-weight="600" letter-spacing="-3.5" fill="{t["accent"]}">Intelligence.</text>
<text x="56" y="300" {FONT} font-size="24" fill="{t["text"]}">Generative AI &amp; Python Engineer</text>
<text x="56" y="332" {BODY} font-size="14" fill="{t["muted"]}">LLMs · RAG · Agentic AI · Computer Vision · Automation</text>
<text x="56" y="372" {MONO} font-size="11" fill="{t["faint"]}">Hyderabad, India · Nice Digitals</text>
<text x="1176" y="380" text-anchor="end" {MONO} font-size="10" fill="{t["faint"]}">CONCEPTUAL ENGINEERING DEMONSTRATION</text>
</svg>'''

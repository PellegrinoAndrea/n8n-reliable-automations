"""Render each workflow JSON as a simple SVG diagram (nodes + connections)."""
import json, sys, glob, html, os
COL = {"webhook": "#ff6d5a", "Trigger": "#ff6d5a", "httpRequest": "#7c5cff", "code": "#f59e0b", "if": "#10b981",
       "googleSheets": "#16a34a", "telegram": "#0ea5e9", "gmail": "#ef4444", "html": "#6366f1", "set": "#64748b"}
def color(t):
    for k, v in COL.items():
        if k.lower() in t.lower(): return v
    return "#475569"
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    w = json.load(open(f)); ns = [n for n in w["nodes"] if "stickyNote" not in n["type"]]
    xs = [n["position"][0] for n in ns]; ys = [n["position"][1] for n in ns]
    ox, oy = min(xs) - 40, min(ys) - 80; W = max(xs) - ox + 220; H = max(ys) - oy + 120
    pos = {n["name"]: (n["position"][0] - ox, n["position"][1] - oy) for n in ns}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Arial" font-size="13">',
           f'<rect width="100%" height="100%" fill="#0f172a"/><text x="20" y="30" fill="#f8fafc" font-size="17" font-weight="bold">{html.escape(w["name"])}</text>',
           '<defs><marker id="a" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L9,3 L0,6" fill="#94a3b8"/></marker></defs>']
    for a, v in w["connections"].items():
        for bi, br in enumerate(v["main"]):
            for c in br:
                (x1, y1), (x2, y2) = pos[a], pos[c["node"]]
                lab = "" if len(v["main"]) == 1 else ("true" if bi == 0 else "false")
                out.append(f'<line x1="{x1+160}" y1="{y1+25}" x2="{x2}" y2="{y2+25}" stroke="#94a3b8" stroke-width="2" marker-end="url(#a)"/>')
                if lab: out.append(f'<text x="{(x1+160+x2)/2}" y="{(y1+y2)/2+18}" fill="#cbd5e1" font-size="11">{lab}</text>')
    for n in ns:
        x, y = pos[n["name"]]
        out.append(f'<rect x="{x}" y="{y}" width="160" height="50" rx="10" fill="{color(n["type"])}"/>')
        out.append(f'<text x="{x+80}" y="{y+30}" fill="white" text-anchor="middle">{html.escape(n["name"][:24])}</text>')
        if n.get("retryOnFail"): out.append(f'<text x="{x+80}" y="{y+66}" fill="#fbbf24" text-anchor="middle" font-size="11">retry ×3</text>')
    out.append("</svg>")
    open(f[:-5] + ".svg", "w").write("\n".join(out))
    print("ok", os.path.basename(f))

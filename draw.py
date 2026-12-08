"""Draws the profile cards into assets/. With GH_TOKEN set, also draws live GitHub numbers."""
import datetime as dt, json, os, urllib.request
from html import escape

LOGIN = "Dhruvdesai793"
BG, PANEL, LINE, INK, MUTED, HOT = "#0e0e11", "#17171c", "#2a2a32", "#f1f1ec", "#9a9aa3", "#ff7b55"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

def text(x, y, s, size=16, fill=INK, bold=400, mono=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" '
            f'font-weight="{bold}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')

def rect(x, y, w, h, fill, r=12, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'

def save(name, w, h, label, body, card=True):
    back = (f'<defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#22222a"/></pattern></defs>'
            + rect(0, 0, w, h, BG, 22) + rect(0, 0, w, h, "url(#d)", 22, LINE)) if card else ""
    with open(f"assets/{name}.svg", "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">{back}{body}</svg>')

def chips(x, y, items):
    out = ""
    for i, t in enumerate(items):
        w = int(len(t) * 8.6 + 30)
        out += rect(x, y, w, 36, PANEL, 18, HOT if i == 0 else LINE) + text(x + w / 2, y + 23, t, 14, mono=True, anchor="middle")
        x += w + 12
    return out

def static_cards():
    save("hero", 1200, 300, "Hi, I'm Dhruv. Exploring the systems underneath modern deep learning.",
         text(64, 120, "Hi, I'm", 68, bold=800) + rect(300, 56, 232, 84, HOT) + text(416, 120, "Dhruv", 68, BG, 800, anchor="middle")
         + text(64, 184, "Exploring the systems underneath modern deep learning.", 25, "#c4c4ca")
         + chips(64, 220, ["systems / deep learning", "kernels", "compiler paths", "tensor layouts"])
         + '<g transform="rotate(-4 1040 70)">' + rect(940, 46, 200, 48, HOT, 10) + text(1040, 77, "Dhruv Desai", 19, BG, 700, True, "middle") + "</g>")
    for name, label, sub, hot in [("btn-github", "GitHub", "@Dhruvdesai793", True), ("btn-medium", "Medium", "@blixture793", False), ("btn-linkedin", "LinkedIn", "Dhruv Desai", False)]:
        save(name, 270, 48, f"{label} {sub}", rect(1, 1, 268, 46, HOT if hot else PANEL, 12, HOT if hot else LINE)
             + text(18, 30, label, 17, BG if hot else INK, 700, True) + text(112, 30, sub, 14, BG if hot else MUTED, mono=True), card=False)
    rows = [("$", "whoami"), ("", "Dhruv Desai  ·  systems / deep learning  ·  learning by building"),
            ("$", "cat focus.txt"), ("→", "FlashAttention · torch.compile() · Torch Dispatcher"), ("→", "Tensor layouts · Kernel fusion · Triton"),
            ("$", "cat learned.txt"), ("→", "tensor fundamentals · storage and strides · memory layout"), ("→", "broadcasting · autograd · CNNs: LeNet, ResNeXt, DenseNet"),
            ("$", "cat next.txt"), ("→", "RNN → Transformers → RL")]
    body = rect(24, 24, 1152, 432, "#121217", 14, LINE) + "".join(f'<circle cx="{50 + i*22}" cy="52" r="6" fill="{c}"/>' for i, c in enumerate([HOT, "#45454f", "#45454f"]))
    body += text(600, 57, "dhruv@desai: ~", 14, MUTED, mono=True, anchor="middle")
    for i, (p, t) in enumerate(rows):
        y = 108 + i * 35
        body += text(64, y, p, 18, HOT, 700, True) + text(92, y, t, 18, INK if p == "$" else "#c4c4ca", mono=True)
    save("terminal", 1200, 480, " ".join(t for _, t in rows), body)
    tools = [("Languages", "Python · C++ · C · TypeScript"), ("Deep learning", "PyTorch · NumPy · OpenCV"), ("Backend", "FastAPI · Node.js · Express"),
             ("Frontend", "React · Next.js · Tailwind CSS"), ("Systems", "Linux · Docker · Git")]
    body = text(48, 72, "Toolkit", 34, bold=800)
    for i, (k, v) in enumerate(tools):
        y = 100 + i * 56
        body += rect(48, y, 1104, 46, PANEL, 12, LINE) + text(72, y + 29, k, 17, HOT, 700, True) + text(300, y + 29, v, 18)
    save("toolkit", 1200, 400, "Toolkit: " + "; ".join(f"{k}: {v}" for k, v in tools), body)

def fetch(token):
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": LOGIN}}).encode(),
                                 {"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def live_cards(cal):
    if cal is None:
        for name, h, title in [("stats", 270, "On GitHub"), ("heatmap", 340, "Contributions per day"), ("months", 340, "Contributions per month")]:
            save(name, 1200, h, f"{title}: waiting for the first run", text(48, 72, title, 34, bold=800)
                 + text(600, h / 2 + 30, "run the “Redraw profile cards” action to fill this in", 18, MUTED, mono=True, anchor="middle"))
        return
    weeks = cal["weeks"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    months = {}
    for d, n in days:
        months[(d.year, d.month)] = months.get((d.year, d.month), 0) + n
    best_m, best_d = max(months, key=months.get), max(days, key=lambda x: x[1])
    stats = [(cal["totalContributions"], "contributions in the last year"), (months[best_m], f"best month, {dt.date(*best_m, 1):%b %Y}"),
             (best_d[1], f"best day, {best_d[0]:%d %b %Y}")]
    body = text(48, 70, "On GitHub", 34, bold=800) + text(1152, 68, f"updated {days[-1][0]:%d %b %Y}", 14, MUTED, mono=True, anchor="end")
    for i, (n, label) in enumerate(stats):
        x = 48 + i * 374
        body += rect(x, 100, 356, 130, HOT if i == 0 else PANEL, 14, LINE) + text(x + 24, 168, f"{n:,}", 54, BG if i == 0 else INK, 800) + text(x + 24, 204, label, 15, BG if i == 0 else MUTED, mono=True)
    save("stats", 1200, 270, "; ".join(f"{n} {l}" for n, l in stats), body)

    recent = weeks[-26:]
    top = max([d["contributionCount"] for w in recent for d in w["contributionDays"]] + [1])
    total = sum(d["contributionCount"] for w in recent for d in w["contributionDays"])
    body = text(48, 66, f"{total:,} contributions in the last 26 weeks", 28, bold=800)
    for i, w in enumerate(recent):
        for d in w["contributionDays"]:
            n, row = d["contributionCount"], (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            x, y = 60 + i * 42, 94 + row * 33
            body += rect(x, y, 36, 28, PANEL, 6)
            if n:
                a = 0.25 + 0.75 * min(1, (n / top) ** 0.5)
                body += f'<rect x="{x}" y="{y}" width="36" height="28" rx="6" fill="{HOT}" fill-opacity="{a:.2f}"/>' + text(x + 18, y + 19, str(n), 12, BG if a > .6 else INK, 700, True, "middle")
    save("heatmap", 1200, 340, f"{total} contributions in the last 26 weeks", body)

    last = sorted(months)[-12:]
    top = max([months[k] for k in last] + [1])
    body = text(48, 66, "Contributions per month", 28, bold=800)
    for i, k in enumerate(last):
        x, h = 62 + i * 91, max(3, 180 * months[k] / top)
        body += rect(x, 286 - h, 70, h, HOT if months[k] == top else "#6b4034", 6) + text(x + 35, 276 - h, f"{months[k]:,}", 14, INK, 700, True, "middle")
        body += text(x + 35, 312, f"{dt.date(*k, 1):%b}", 14, MUTED, mono=True, anchor="middle")
    save("months", 1200, 340, "Contributions per month: " + ", ".join(f"{dt.date(*k,1):%b %Y} {months[k]}" for k in last), body)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    static_cards()
    token = os.environ.get("GH_TOKEN")
    live_cards(fetch(token) if token else None)

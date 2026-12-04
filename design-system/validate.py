"""Checks tokens.json against the Design System grammar: shapes, name rules, value forms."""
import json, re, sys, os

base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")
t = json.load(open(os.path.join(base, "tokens.json"), encoding="utf-8"))
problems, names = [], {}

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
COLOR = re.compile(r"^(#[0-9a-fA-F]{3,8}|(rgb|rgba|hsl|hsla|oklch|oklab|lab|lch|color)\([^()]*\)|\{[^}]+\})$")
LEN = re.compile(r"^(-?\d*\.?\d+(px|rem|em|%)?|0)$")

themes = [x["id"] for x in t["color"]["themes"]]
color_names = set()

for fam, body in t.items():
    if fam in ("name", "version", "type"):
        continue
    if not isinstance(body, dict) or "tokens" not in body:
        problems.append(f"{fam}: not a {{tokens:[...]}} list — the page would show it empty")
        continue
    if not isinstance(body["tokens"], list):
        problems.append(f"{fam}.tokens is not a list")
        continue
    for tok in body["tokens"]:
        n = tok.get("name", "")
        if not NAME.match(n):
            problems.append(f"{fam}: bad name {n!r}")
        if n in names:
            problems.append(f"duplicate name {n!r} ({names[n]} and {fam}) — one would drop")
        names[n] = fam
        v = tok.get("value")
        vals = list(v.values()) if isinstance(v, dict) else [v]
        if isinstance(v, dict):
            missing = [th for th in themes if th not in v]
            if missing:
                problems.append(f"{fam}.{n}: no value for theme(s) {missing} (inherits the first)")
        for one in vals:
            if fam == "color":
                color_names.add(n)
                if not COLOR.match(str(one)):
                    problems.append(f"color.{n}: value {one!r} would DROP")
            elif fam in ("spacing", "radius"):
                if not LEN.match(str(one)):
                    problems.append(f"{fam}.{n}: value {one!r} is not a valid length")
            elif fam == "shadow":
                if "var(" in str(one) or "url(" in str(one):
                    problems.append(f"shadow.{n}: var()/url() not allowed")

# aliases must point at colors that exist
for tok in t["color"]["tokens"]:
    v = tok["value"]
    for one in (v.values() if isinstance(v, dict) else [v]):
        if str(one).startswith("{") and str(one).strip("{}") not in color_names:
            problems.append(f"color.{tok['name']}: alias {one} points at a missing token")

ty = t["type"]
for g in ty["groups"]:
    if g["family"] not in ty["families"]:
        problems.append(f"type group {g['name']}: family {g['family']!r} not in families")
    for s in g["styles"]:
        if not NAME.match(s["name"]):
            problems.append(f"type style bad name {s['name']!r}")
        if not LEN.match(str(s["fontSize"])):
            problems.append(f"type style {s['name']}: fontSize {s['fontSize']!r} drops the style")

# previews
for p in ("components/Cover/preview.html", "components/GlassBar/preview.html"):
    first = open(os.path.join(base, p), encoding="utf-8").readline()
    if not first.startswith("<!-- @dsCard"):
        problems.append(f"{p}: line 1 is not the @dsCard marker")
    body = open(os.path.join(base, p), encoding="utf-8").read()
    for bad in ("<iframe", "<object", "<embed", "<noscript"):
        if bad in body:
            problems.append(f"{p}: contains {bad}, which make.ts errors on")
if os.path.exists(os.path.join(base, "components/Cover/README.md")):
    problems.append("Cover/ must stay bare or it becomes an ordinary component and the system has no cover")

print(f"colors {len(t['color']['tokens'])} | themes {themes} | "
      f"type styles {sum(len(g['styles']) for g in ty['groups'])} | "
      f"other families {[k for k in t if k not in ('name','version','type','color')]}")
print(("PROBLEMS:\n  " + "\n  ".join(problems)) if problems else "No problems found.")
sys.exit(1 if problems else 0)

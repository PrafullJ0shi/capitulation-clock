"""Small helpers shared by make_figures.py. Tokens come from DESIGN.md."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "light": dict(paper="#F6F2EA", ink="#1B1A18", muted="#5D5A53", rule="#D2CBBC", accent="#A3123A"),
    "dark": dict(paper="#0E0D10", ink="#EFEAE0", muted="#A9A398", rule="#3A3832", accent="#E2486E"),
}
SERIF = "'Source Serif 4', Georgia, serif"
SANS = "'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, fill="ink", family="sans", weight=400, anchor="start", italic=False, T=None, halo=False):
    fam = SERIF if family == "serif" else SANS
    col = T[fill] if T and fill in T else fill
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{col}" '
            f'text-anchor="{anchor}"{st}{(" stroke=" + chr(34) + T["paper"] + chr(34) + " stroke-width=" + chr(34) + "4" + chr(34) + " paint-order=" + chr(34) + "stroke" + chr(34) + " stroke-linejoin=" + chr(34) + "round" + chr(34)) if halo else ""}>{esc(s)}</text>')


def hand(name, colour, theme, x, y, w):
    """Embed a handwritten note image (docs/hand/<name>-<colour>-<theme>.png) at width w."""
    p = ROOT / "docs/hand" / f"{name}-{colour}-{theme}.png"
    if not p.exists():
        return ""
    from PIL import Image
    iw, ih = Image.open(p).size
    h = round(w * ih / iw)
    b64 = base64.b64encode(p.read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{b64}"/>'


def wrap(slug, title, desc, w, h, body, T):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="{slug}-title {slug}-desc"><title id="{slug}-title">{esc(title)}</title>'
            f'<desc id="{slug}-desc">{esc(desc)}</desc>'
            f'<defs><marker id="{slug}-ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{T["muted"]}"/></marker>'
            f'<marker id="{slug}-ac" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{T["accent"]}"/></marker></defs>'
            f'<rect width="{w}" height="{h}" fill="{T["paper"]}"/>{body}</svg>')


def html_page(svg, theme):
    T = THEMES[theme]
    fonts = "".join(f"@font-face{{font-family:'{f}';font-weight:{wt};font-style:{st};src:url('fonts/{fn}.woff2')}}"
                    for f, wt, st, fn in [("Source Serif 4", 400, "normal", "SourceSerif4-Regular"), ("Source Serif 4", 600, "normal", "SourceSerif4-SemiBold"),
                                          ("Source Serif 4", 400, "italic", "SourceSerif4-Italic"), ("IBM Plex Sans", 400, "normal", "IBMPlexSans-Regular"),
                                          ("IBM Plex Sans", 500, "normal", "IBMPlexSans-Medium")])
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>figure</title><style>{fonts}body{{margin:0;background:{T["paper"]}}}svg{{display:block}}</style></head><body>{svg}</body></html>'

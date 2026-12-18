"""Tema visual do perfil (estilo terminal): cores, fontes embutidas, medição de texto e animações.

As fontes (JetBrains Mono e DM Sans, licença OFL) ficam em ../fonts e são embutidas
em cada SVG só com as letras usadas, porque o GitHub não carrega fontes externas.
"""
import base64, html, io, os
from collections import defaultdict
from fontTools.ttLib import TTFont
from fontTools import subset

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "profile")
FONTES = os.path.join(RAIZ, "fonts")
os.makedirs(SAIDA, exist_ok=True)

# paleta: quase preto + rosa + âmbar
BG, SURF, CARD, LINE = "#0a0a0f", "#0f1016", "#13141c", "#262838"
ACC, ACC2, TXT, SOFT, MUT, DIM = "#fb7185", "#fbbf24", "#ececf1", "#c8c9d4", "#8a8ca0", "#5d6075"
GRN, BLU = "#4ade80", "#7dd3fc"

_ARQ = {("mono", 400): "mono-400", ("mono", 500): "mono-400", ("mono", 700): "mono-700",
        ("sans", 400): "sans-400", ("sans", 500): "sans-500", ("sans", 700): "sans-700", ("sans", 800): "sans-800"}
_FAM = {"mono": "NMono", "sans": "NSans"}
_RESERVA = {"mono": "'JetBrains Mono','Cascadia Code',Consolas,Menlo,monospace",
            "sans": "'DM Sans','Segoe UI',Roboto,Arial,sans-serif"}
_fonte, _usado = {}, defaultdict(set)


def _f(fam, w):
    k = _ARQ[(fam, w)]
    if k not in _fonte:
        _fonte[k] = TTFont(os.path.join(FONTES, k + ".ttf"))
    return _fonte[k]


def largura(s, fam="sans", w=400, size=14, ls=0):
    f = _f(fam, w)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    tot = sum(hmtx[cmap.get(ord(c), cmap.get(32))][0] for c in s)
    return tot * size / upm + ls * len(s)


def e(s):
    return html.escape(str(s), quote=True)


def t(x, y, s, size=14, fill=TXT, fam="sans", w=400, anchor="start", ls=0, extra=""):
    s = str(s)
    _usado[(fam, w)].update(s)
    it = ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{_FAM[fam]},{_RESERVA[fam]}" font-size="{size}" '
            f'font-weight="{w}"{it} fill="{fill}" text-anchor="{anchor}"{l} xml:space="preserve" {extra}>{e(s)}</text>')


def caps(x, y, s, fill=MUT, size=10.5, w=700, anchor="start", ls=2.2):
    return t(x, y, s.upper(), size, fill, "mono", w, anchor, ls)


def quebrar(s, maxw, fam="sans", w=400, size=14):
    linhas, cur = [], ""
    for p in s.split():
        tent = f"{cur} {p}".strip()
        if cur and largura(tent, fam, w, size) > maxw:
            linhas.append(cur); cur = p
        else:
            cur = tent
    return linhas + ([cur] if cur else [])


def _css():
    out = []
    for (fam, w), chars in _usado.items():
        f = TTFont(os.path.join(FONTES, _ARQ[(fam, w)] + ".ttf"))
        o = subset.Options(); o.flavor = "woff"; o.layout_features = ["kern", "liga", "lnum"]
        s = subset.Subsetter(o); s.populate(text="".join(chars) + " "); s.subset(f)
        buf = io.BytesIO(); f.flavor = "woff"; f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        st = "normal"
        out.append(f"@font-face{{font-family:{_FAM[fam]};font-weight:{w};font-style:{st};"
                   f"src:url(data:font/woff;base64,{b64}) format('woff')}}")
    return "".join(out)


def svg(nome, w, h, titulo, corpo, defs=""):
    css = _css(); _usado.clear()
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n<title>{e(titulo)}</title>\n'
           f'<defs><style>{css}text{{font-variant-numeric:lining-nums;font-feature-settings:"lnum" 1}}</style>{defs}</defs>\n{corpo}\n</svg>\n')
    with open(os.path.join(SAIDA, nome + ".svg"), "w", encoding="utf-8") as fh:
        fh.write(doc)


# ---------- animações ----------
# Regra: o estado final fica nos atributos. A animação só parte do estado inicial,
# então a imagem continua completa onde animação SVG não roda.
def anim(attr, de, para, inicio, dur):
    T = inicio + dur; k = inicio / T if T else 0
    return (f'<animate attributeName="{attr}" values="{de};{de};{para}" keyTimes="0;{k:.3f};1" dur="{T:.2f}s" '
            f'fill="freeze" calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1"/>')


def surgir(inicio, corpo, dy=10, dur=.6):
    T = inicio + dur; k = inicio / T
    return (f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{T:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 {dy};0 0" '
            f'keyTimes="0;{k:.3f};1" dur="{T:.2f}s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1"/>{corpo}</g>')


def linha_crescendo(x1, y, x2, cor, inicio=.2, dur=.9, esp=1):
    return (f'<rect x="{x1:.1f}" y="{y - esp / 2:.1f}" width="{x2 - x1:.1f}" height="{esp}" fill="{cor}">'
            + anim("width", 0, round(x2 - x1, 1), inicio, dur) + '</rect>')

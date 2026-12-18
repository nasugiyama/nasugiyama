"""Gera os SVGs de atividade no GitHub: números, linguagens, heatmap e heatmap 3D.

Uso:  python scripts/stats.py
Lê só dados públicos. No workflow, o GITHUB_TOKEN entra no cabeçalho para evitar o
limite de requisições da API.
"""
import datetime as dt, json, math, os, re, urllib.request
from collections import Counter
from tema import *

USUARIO = os.environ.get("PERFIL_USUARIO", "nasugiyama")
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
NIVEIS = ["#1a1b25", "#4a1f30", "#8a2c4a", "#d4506f", "#fda4af"]


def baixar(url, api=True):
    h = {"User-Agent": "perfil-readme"}
    if api:
        h["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        corpo = r.read().decode("utf-8")
    return json.loads(corpo) if api else corpo


def contribuicoes():
    """[(data, nível 0-4, quantidade)] do calendário público do perfil."""
    pg = baixar(f"https://github.com/users/{USUARIO}/contributions", api=False)
    dias = {}
    for m in re.finditer(r'<td[^>]*?data-date="([\d-]+)"[^>]*?id="([^"]+)"[^>]*?data-level="(\d)"', pg):
        dias[m.group(2)] = [m.group(1), int(m.group(3)), 0]
    for m in re.finditer(r'<tool-tip[^>]*?for="([^"]+)"[^>]*>([^<]*)</tool-tip>', pg):
        n = re.match(r"\s*(\d[\d,]*) contribution", m.group(2))
        if m.group(1) in dias and n:
            dias[m.group(1)][2] = int(n.group(1).replace(",", ""))
    # se a dica não trouxer o número, um dia colorido conta pelo menos 1
    return sorted((dt.date.fromisoformat(d), lv, max(n, 1 if lv else 0)) for d, lv, n in dias.values())


def numeros(dias):
    usuario = baixar(f"https://api.github.com/users/{USUARIO}")
    repos = [r for r in baixar(f"https://api.github.com/users/{USUARIO}/repos?per_page=100") if not r["fork"]]
    total = sum(n for _, _, n in dias)
    ativos = sum(1 for _, _, n in dias if n)
    maior = atual = 0
    for _, _, n in dias:
        atual = atual + 1 if n else 0
        maior = max(maior, atual)
    estrelas = sum(r["stargazers_count"] for r in repos)
    return [(total, "Contribuições no ano"), (ativos, "Dias ativos"), (maior, "Maior sequência"),
            (usuario["public_repos"], "Repositórios")], repos


def svg_numeros(itens, hoje):
    W, H = 880, 150
    s = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>']
    cw = (W - 40) / len(itens)
    for i, (n, rot) in enumerate(itens):
        x = 20 + i * cw + cw / 2
        s.append(surgir(.15 + i * .1, t(x, 78, f"{n:,}".replace(",", "."), 50, TXT, "sans", 800, "middle")
                        + caps(x, 108, rot, MUT, 9.5, 500, "middle", 2.2)))
        if i:
            s.append(f'<line x1="{20+i*cw:.1f}" y1="40" x2="{20+i*cw:.1f}" y2="112" stroke="{LINE}"/>')
    s.append(caps(W - 22, H - 14, f"Atualizado em {hoje:%d/%m/%Y}", DIM, 8.5, 500, "end", 1.8))
    svg("stats", W, H, "Atividade no GitHub: " + ", ".join(f"{n} {r.lower()}" for n, r in itens), "\n".join(s))


def svg_linguagens(repos):
    tot = Counter()
    for r in repos:
        for lg, b in baixar(r["languages_url"]).items():
            tot[lg] += b
    W, H = 880, 128
    s = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>',
         caps(28, 38, "Linguagens nos repositórios", ACC2, 10, 700, ls=2.6)]
    soma = sum(tot.values()) or 1
    top = tot.most_common(5)
    resto = soma - sum(b for _, b in top)
    if resto > 0: top.append(("Outras", resto))
    cores = ["#fb7185", "#fbbf24", "#7dd3fc", "#4ade80", "#c084fc", "#5d6075"]
    x, bw = 28, W - 56
    s.append(f'<clipPath id="bar"><rect x="28" y="56" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    for i, (lg, b) in enumerate(top):
        w = bw * b / soma
        s.append(f'<rect x="{x:.1f}" y="56" width="{w+.5:.1f}" height="10" fill="{cores[i]}">' + anim("width", 0, round(w + .5, 1), .2 + i * .12, .7) + '</rect>')
        x += w
    s.append('</g>')
    x = 28
    for i, (lg, b) in enumerate(top):
        rot = f"{lg} {100*b/soma:.1f}%".replace(".", ",")
        s.append(f'<circle cx="{x+5}" cy="{97}" r="5" fill="{cores[i]}"/>' + t(x + 16, 102, rot, 13.5, SOFT, "sans", 500))
        x += largura(rot, "sans", 500, 13.5) + 44
    svg("languages", W, H, "Linguagens: " + ", ".join(f"{lg} {100*b/soma:.0f}%" for lg, b in top), "\n".join(s))


def svg_heatmap(dias):
    W, H = 880, 210
    c, g = 12.5, 3.2
    semanas = []
    for d, lv, n in dias:
        if not semanas or d.weekday() == 6: semanas.append([])
        semanas[-1].append((d, lv, n))
    x0, y0 = 58, 62
    total = sum(n for _, _, n in dias)
    s = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>',
         t(28, 40, f"{total:,}".replace(",", "."), 22, TXT, "sans", 800),
         t(36 + largura(f"{total:,}".replace(",", "."), "sans", 800, 22), 40, "contribuições no último ano", 14, MUT)]
    for i, nome in enumerate(["seg", "qua", "sex"]):
        s.append(t(x0 - 10, y0 + (1 + 2 * i) * (c + g) + c - 2, nome, 10.5, DIM, anchor="end"))
    mes_ant = None
    for wi, sem in enumerate(semanas):
        x = x0 + wi * (c + g)
        m = sem[0][0].month
        if m != mes_ant and sem[0][0].day <= 7 and wi < len(semanas) - 2:
            s.append(t(x, y0 - 10, MESES[m - 1], 10.5, DIM))
        mes_ant = m
        for d, lv, n in sem:
            y = y0 + ((d.weekday() + 1) % 7) * (c + g)
            b = .1 + wi * .012
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{c}" height="{c}" rx="2.5" fill="{NIVEIS[lv]}">'
                     + (anim("opacity", 0, 1, b, .4) if lv else "") + f'<title>{n} em {d:%d/%m/%Y}</title></rect>')
    lx = W - 28 - 5 * (c + g) - largura("mais", "sans", 400, 10.5)
    s.append(t(lx - 8, H - 22, "menos", 10.5, DIM, anchor="end"))
    for i, cor in enumerate(NIVEIS):
        s.append(f'<rect x="{lx+i*(c+g):.1f}" y="{H-32}" width="{c}" height="{c}" rx="2.5" fill="{cor}"/>')
    s.append(t(lx + 5 * (c + g) + 4, H - 22, "mais", 10.5, DIM))
    svg("heatmap", W, H, f"{total} contribuições no último ano", "\n".join(s))


def _clarear(hexcor, f):
    r, g_, b = (int(hexcor[i:i + 2], 16) for i in (1, 3, 5))
    m = lambda v: max(0, min(255, int(v * f)))
    return f"#{m(r):02x}{m(g_):02x}{m(b):02x}"


def svg_heatmap_3d(dias):
    W, H = 880, 330
    ew, ed = (12.6, -2.6), (7.6, 4.6)  # vetores: semana e dia da semana
    semanas = []
    for d, lv, n in dias:
        if not semanas or d.weekday() == 6: semanas.append([])
        semanas[-1].append((d, lv, n))
    maxn = max([n for _, _, n in dias] + [1])
    ox, oy = 70, 280
    cel = []
    for wi, sem in enumerate(semanas):
        for d, lv, n in sem:
            di = (d.weekday() + 1) % 7
            cel.append((di * ed[1] + wi * ew[1], wi, di, lv, n, d))
    s = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>',
         caps(28, 40, "Contribuições em 3D", ACC2, 10, 700, ls=2.6),
         t(28, 64, "A altura de cada dia mostra quantas contribuições houve.", 13, MUT)]
    k = .82
    a, b = (ew[0] * k, ew[1] * k), (ed[0] * k, ed[1] * k)
    for _, wi, di, lv, n, d in sorted(cel):
        bx, by = ox + wi * ew[0] + di * ed[0], oy + wi * ew[1] + di * ed[1]
        h = 2 + (64 * math.sqrt(n / maxn) if n else 0)
        cor = NIVEIS[lv] if lv else "#1c1d28"
        p0 = (bx, by - h); p1 = (bx + a[0], by - h + a[1]); p2 = (p1[0] + b[0], p1[1] + b[1]); p3 = (bx + b[0], by - h + b[1])
        pt = lambda *ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
        frente = pt(p3, p2, (p2[0], p2[1] + h), (p3[0], p3[1] + h))
        lado = pt(p1, p2, (p2[0], p2[1] + h), (p1[0], p1[1] + h))
        topo = pt(p0, p1, p2, p3)
        s.append(f'<g><title>{n} em {d:%d/%m/%Y}</title><polygon points="{frente}" fill="{_clarear(cor, .62)}"/>'
                 f'<polygon points="{lado}" fill="{_clarear(cor, .8)}"/><polygon points="{topo}" fill="{cor}"/></g>')
    svg("heatmap-3d", W, H, "Contribuições no último ano em 3D", "\n".join(s))


if __name__ == "__main__":
    dias = contribuicoes()
    itens, repos = numeros(dias)
    svg_numeros(itens, dt.date.today())
    svg_linguagens(repos)
    svg_heatmap(dias)
    svg_heatmap_3d(dias)
    print("ok:", itens)

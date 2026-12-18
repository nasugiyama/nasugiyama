"""Gera as partes fixas do perfil (cabeçalho, seções, cartões) e o README.md.

Uso:  python scripts/gerar.py
Para mudar textos, projetos ou números, edite os DADOS logo abaixo e rode de novo.
As estatísticas do GitHub ficam em scripts/stats.py (atualizadas pelo workflow).
"""
import base64, hashlib, os
from tema import *

# ============================ DADOS ============================
NOME = "Natasha Sugiyama"
USUARIO = "natasha"
CARGO = "Power Platform Specialist · Power BI · Automação"
FRASES = [  # o cabeçalho digita e apaga uma por vez
    "transformo dados em decisões",
    "apps no Power Apps, fluxos no Power Automate",
    "dashboards no Power BI para empresas globais",
    "pós em Engenharia de Dados e IA em andamento",
]
NUMEROS = [("4+", "anos de exp."), ("44", "certificados"), ("29", "desafios"), ("3", "idiomas")]
STATUS = "aberta a oportunidades remotas"

SOBRE = ("Especialista em Power Platform com mais de 4 anos transformando dados em decisões. "
         "Desenvolvo apps no Power Apps, automatizo processos com Power Automate e crio dashboards "
         "estratégicos no Power BI, com modelagem Star Schema, DAX, SQL, M e Python, além de "
         "integrações via APIs REST, SharePoint e Dataverse.")
INFOS = [("especialidade", "Power Platform & Analytics"), ("modalidade", "Remoto · projetos globais"),
         ("estudando", "Pós em Eng. de Dados e IA")]
CLIENTES = ["Mars", "Royal Canin", "Johnson & Johnson", "Itaú", "DiDi", "Renner", "Minerva"]

IMPACTO = [  # (número, rótulo, título, descrição)
    ("−50%", "tempo", "Tempo de análise", "de relatórios operacionais, com automações em Power BI"),
    ("+35%", "precisão", "Acuracidade dos dados", "usados pelos times comercial e financeiro"),
    ("30%", "velocidade", "Carregamento mais rápido", "de dashboards, inclusive no celular"),
]
IMPACTO_ONDE = "consultoria power bi · dataside"
XPERIUN = [("44", "certificados"), ("29", "desafios"), ("28.583", "xp")]

TRAJETORIA = [  # do mais recente para o mais antigo: (período, empresa, cargo, destaque)
    ("2024 — hoje", "NUMEN", "Power Platform Developer", "Power Apps, Power Automate, Dataverse e APIs REST"),
    ("2024", "4Data Driven", "Data Visualization Specialist", "Dashboards para Itaú e DiDi"),
    ("2023 — 2024", "Dataside", "Consultor Power BI", "BI para Renner e Minerva"),
    ("2019 — 2022", "Grupo BIMBO", "Analista MDM Pleno", "Gestão de dados mestres"),
]

XP_URL = "https://app.xperiun.com/in/natashasugiyama"
PROJETOS = [  # (slug, título, categoria, selo, descrição, tecnologias, mini-visual, link)
    ("copa", "Copa 2026 Predict", "modelo preditivo · python", "AO VIVO",
     "Rating ELO, regressão de Poisson e simulação Monte Carlo para prever a Copa do Mundo, com atualização em tempo real.",
     ["Python", "Streamlit", "PostgreSQL"], "barras", "https://copa2026-predict-fyromonubvtaag2awcrucp.streamlit.app"),
    ("b2b", "Vendas B2B Global", "power bi · comercial", None,
     "Une todos os centros de distribuição globais: vendas brutas, devoluções, margem e performance por região e canal.",
     ["Power BI", "DAX", "Star Schema"], "linha", XP_URL),
    ("dre", "DRE automatizada", "power bi · finanças", None,
     "Demonstração do Resultado com análises vertical e horizontal, para a prestação de contas à matriz americana.",
     ["Power BI", "DAX", "Figma"], "cascata", XP_URL),
    ("metas", "Faturamento × Meta", "power bi · comercial", None,
     "Faturamento líquido contra a meta mensal de cada supervisor B2B, por categoria de produto.",
     ["Power BI", "SQL"], "metas", XP_URL),
    ("margem", "Vendas e Margem", "power bi · automação", None,
     "Automatiza o cálculo mensal de faturamento bruto e líquido, desconto e margem, sem retrabalho manual.",
     ["Power BI", "DAX"], "rosca", XP_URL),
    ("portfolio", "Portfólio completo", "site · todos os projetos", None,
     "Experiência, projetos, formação e idiomas em um só lugar, em português e inglês.",
     ["HTML", "GitHub Pages"], "grade", "https://nasugiyama.github.io"),
]
LINKEDIN = "https://www.linkedin.com/in/natashasugiyama"
SITE = "https://nasugiyama.github.io"
SECOES = [  # (slug, número, comando no prompt, rótulo à direita)
    ("about", 1, "cat sobre.md", "sobre"),
    ("impact", 2, "./conquistas --top", "conquistas"),
    ("journey", 3, "git log --oneline", "trajetória"),
    ("projects", 4, "ls projetos/", "projetos"),
    ("stack", 5, "cat stack.txt", "tecnologias"),
    ("activity", 6, "gh stats --ano", "atividade"),
]
# ===============================================================

PONTOS = (f'<pattern id="pt" width="24" height="24" patternUnits="userSpaceOnUse">'
          f'<circle cx="2" cy="2" r="1.1" fill="{ACC}" fill-opacity=".10"/></pattern>')


def seq(x, y, partes, size, fam="mono", w=400):
    """texto em pedaços coloridos lado a lado; devolve (svg, x final)."""
    out = []
    for s_, cor, *pw in partes:
        ww = pw[0] if pw else w
        out.append(t(x, y, s_, size, cor, fam, ww))
        x += largura(s_, fam, ww, size)
    return "".join(out), x


def cursor_bloco(x, y, h, cor=ACC, w=9):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" fill="{cor}">'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')


def digitar(X0, Y0, FS, frases, cor=TXT, cor_cursor=ACC):
    """frases digitadas e apagadas em ciclo; a primeira fica visível se não houver animação."""
    passo, apaga, segura, pausa = .06, .022, 2.0, .45
    fatias = [len(f) * passo + segura + len(f) * apaga + pausa for f in frases]
    D, ini, defs, corpo, ck, cv = sum(fatias), 0, "", [], [], []

    def limpar(ks, vs):
        par = []
        for k, v in zip(ks, vs):
            if par and abs(k - par[-1][0]) < 1e-6: par[-1] = (k, v)
            else: par.append((k, v))
        if par[-1][0] < 1: par.append((1, 0))
        return ";".join(f"{k:.4f}" for k, _ in par), par

    for i, f in enumerate(frases):
        larg = [largura(f[:k], "mono", 400, FS) for k in range(len(f) + 1)]
        ks, vs = ([0], [0]) if i else ([], [])
        tempo = ini
        for k in range(len(f) + 1):
            ks.append(tempo / D); vs.append(larg[k]); tempo += passo
        tempo += segura - passo
        for k in range(len(f), -1, -1):
            ks.append(tempo / D); vs.append(larg[k]); tempo += apaga
        ck += ks[1 if i else 0:]; cv += vs[1 if i else 0:]
        kt, par = limpar(ks, vs)
        defs += (f'<clipPath id="ty{i}"><rect x="{X0}" y="{Y0-FS-4}" height="{FS+12}" width="{larg[-1] if i == 0 else 0:.1f}">'
                 f'<animate attributeName="width" dur="{D:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" '
                 f'values="{";".join(f"{v:.1f}" for _, v in par)}"/></rect></clipPath>')
        corpo.append(f'<g clip-path="url(#ty{i})">' + t(X0, Y0, f, FS, cor, "mono") + '</g>')
        ini += fatias[i]
    kt, par = limpar(ck, cv)
    x0 = X0 + 2 + largura(frases[0], "mono", 400, FS)
    corpo.append(f'<rect x="{x0:.1f}" y="{Y0-FS+2}" width="{FS*.55:.1f}" height="{FS+2}" fill="{cor_cursor}">'
                 f'<animate attributeName="x" dur="{D:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" '
                 f'values="{";".join(f"{X0 + 2 + v:.1f}" for _, v in par)}"/>'
                 f'<animate attributeName="opacity" values="1;1;.15;.15" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    return defs, "".join(corpo)


def cabecalho():
    W, H = 1200, 400
    foto = base64.b64encode(open(os.path.join(FONTES, "foto.jpg"), "rb").read()).decode()
    defs = (PONTOS +
            f'<radialGradient id="g1" cx=".14" cy=".2" r=".55"><stop offset="0" stop-color="{ACC}" stop-opacity=".22"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="g2" cx=".88" cy=".95" r=".5"><stop offset="0" stop-color="{ACC2}" stop-opacity=".13"/><stop offset="1" stop-color="{ACC2}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="nm" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC2}"/></linearGradient>'
            f'<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC2}"/></linearGradient>'
            f'<clipPath id="ft"><rect x="902" y="74" width="232" height="232" rx="22"/></clipPath>'
            f'<clipPath id="rv"><rect x="0" y="0" width="760" height="{H}">{anim("width", 0, 760, .15, 1.3)}</rect></clipPath>')
    s = [f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
         f'<rect width="{W}" height="{H}" rx="14" fill="url(#pt)"/><rect width="{W}" height="{H}" rx="14" fill="url(#g1)"/><rect width="{W}" height="{H}" rx="14" fill="url(#g2)"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>',
         # barra da janela do terminal
         f'<path d="M14 .5H{W-14}A13.5 13.5 0 0 1 {W-.5} 14V36H.5V14A13.5 13.5 0 0 1 14 .5Z" fill="{CARD}"/><line x1="0" y1="36" x2="{W}" y2="36" stroke="{LINE}"/>',
         '<circle cx="24" cy="18" r="6" fill="#ff5f57"/><circle cx="44" cy="18" r="6" fill="#febc2e"/><circle cx="64" cy="18" r="6" fill="#28c840"/>',
         t(W / 2, 23, f"{USUARIO}@github: ~/perfil — zsh", 12, MUT, "mono", 400, "middle")]
    p, _ = seq(72, 92, [(USUARIO, GRN, 700), (" ~/perfil", BLU, 700), (" ❯ ", ACC, 700), ("whoami", TXT, 400)], 15)
    s.append(surgir(.05, p, 0, .3))
    s.append(f'<g clip-path="url(#rv)">' + t(68, 168, NOME, 70, "url(#nm)", "sans", 800) + '</g>')
    s.append(surgir(.9, t(72, 208, CARGO, 19, SOFT, "sans", 500), 6))
    pr, xx = seq(72, 258, [("❯ ", ACC, 700)], 17)
    d2, corpo = digitar(xx, 258, 17, FRASES)
    defs += d2
    s.append(surgir(1.1, pr + corpo, 0, .3))
    x = 72
    for i, (n, rot) in enumerate(NUMEROS):
        w = max(largura(n, "sans", 800, 24), largura(rot.upper(), "mono", 700, 9.5, 1.6)) + 34
        s.append(surgir(1.3 + i * .1, f'<rect x="{x}" y="298" width="{w:.1f}" height="64" rx="10" fill="{CARD}" stroke="{LINE}"/>'
                                     f'<rect x="{x}" y="310" width="3" height="40" rx="1.5" fill="{[ACC, ACC2, GRN, BLU][i]}"/>'
                                     + t(x + 17, 330, n, 24, TXT, "sans", 800) + caps(x + 17, 350, rot, MUT, 9.5, 700, ls=1.6)))
        x += w + 12
    # foto em moldura de janela, com linha de varredura
    s.append(surgir(.4, f'<rect x="896" y="68" width="244" height="244" rx="26" fill="none" stroke="url(#bd)" stroke-width="2" stroke-opacity=".9"/>'
                        f'<image href="data:image/jpeg;base64,{foto}" xlink:href="data:image/jpeg;base64,{foto}" x="902" y="74" width="232" height="232" clip-path="url(#ft)" preserveAspectRatio="xMidYMid slice"/>'
                        f'<g clip-path="url(#ft)"><rect x="902" y="74" width="232" height="2" fill="{ACC}" fill-opacity=".55">'
                        f'<animate attributeName="y" values="74;306;74" dur="5s" repeatCount="indefinite"/></rect></g>', 0, .8))
    bw = largura(STATUS, "mono", 400, 11.5) + 40
    s.append(surgir(1.5, f'<rect x="{1018-bw/2:.1f}" y="330" width="{bw:.1f}" height="30" rx="15" fill="{GRN}" fill-opacity=".08" stroke="{GRN}" stroke-opacity=".45"/>'
                         f'<circle cx="{1018-bw/2+18:.1f}" cy="345" r="3.8" fill="{GRN}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                         + t(1018 - bw / 2 + 30, 349, STATUS, 11.5, GRN, "mono")))
    svg("header", W, H, f"{NOME} — {CARGO}. " + "; ".join(FRASES), "\n".join(s), defs)


def titulo(slug, n, cmd, dica):
    W, H = 880, 50
    s = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{CARD}" stroke="{LINE}"/>',
         f'<rect x="0" y="12" width="4" height="26" rx="2" fill="{ACC}"/>',
         t(22, 31, f"{n:02d}", 13, ACC, "mono", 700)]
    p, x = seq(54, 31, [(USUARIO, GRN, 700), (" ~/perfil", BLU, 700), (" ❯ ", ACC, 700), (cmd, TXT, 700)], 14.5)
    s += [p, cursor_bloco(x + 6, 18, 17, ACC),
          caps(W - 22, 30, dica, MUT, 10.5, 400, "end", 2.4)]
    svg("title-" + slug, W, H, f"{n:02d} / {dica}", "\n".join(s))


def cartao(W, H, cor=ACC, cx=".95", cy="0"):
    gid = "gl" + hashlib.md5(repr((W, H, cor, cx, cy)).encode()).hexdigest()[:6]
    return (f'<defs><radialGradient id="{gid}" cx="{cx}" cy="{cy}" r=".8"><stop offset="0" stop-color="{cor}" stop-opacity=".13"/>'
            f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{CARD}" stroke="{LINE}"/>'
            f'<rect width="{W}" height="{H}" rx="12" fill="url(#{gid})"/>')


def sobre():
    W = 880
    s = [t(32, 46, "// sobre.md", 12.5, ACC, "mono", 700)]
    ls_ = quebrar(SOBRE, W - 64, "sans", 400, 16.5)
    for i, l in enumerate(ls_):
        s.append(t(32, 82 + i * 28, l, 16.5, SOFT))
    y = 82 + len(ls_) * 28 + 10
    cw = (W - 64) / 3
    for i, (k, v) in enumerate(INFOS):
        x = 32 + i * (cw + 0)
        bw = cw - 12
        s.append(surgir(.2 + i * .12, f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="62" rx="8" fill="{BG}" stroke="{LINE}"/>'
                                      + caps(x + 16, y + 24, k, [ACC, ACC2, GRN][i], 9.5, 700, ls=2)
                                      + t(x + 16, y + 47, v, 15.5, TXT, "sans", 700)))
    y += 92
    partes = [("clientes", BLU), (" = [", MUT)]
    for i, c in enumerate(CLIENTES):
        partes.append((f'"{c}"', ACC2))
        if i < len(CLIENTES) - 1: partes.append((", ", MUT))
    partes.append(("]", MUT))
    p, _ = seq(32, y, partes, 13)
    s.append(surgir(.6, p, 0))
    H = y + 32
    svg("about", W, H, "Sobre: " + SOBRE, cartao(W, H) + "\n".join(s))


def impacto():
    W = 880
    cw, ch, s = 280, 210, []
    cores = [ACC, ACC2, GRN]
    for i, (num, rot, tit, desc) in enumerate(IMPACTO):
        x, c = i * (cw + 20), cores[i]
        g = [f'<g transform="translate({x} 0)">', cartao(cw, ch, c, ".1", "0"),
             f'<rect x="0" y="0" width="{cw}" height="4" rx="2" fill="{c}"/>',
             f'<circle cx="62" cy="66" r="38" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".6" stroke-width="2"/>',
             f'<circle cx="62" cy="66" r="45" fill="none" stroke="{c}" stroke-opacity=".3" stroke-dasharray="3 5">'
             f'<animateTransform attributeName="transform" type="rotate" from="0 62 66" to="360 62 66" dur="14s" repeatCount="indefinite"/></circle>',
             t(62, 74, num, 21, c, "sans", 800, "middle"),
             caps(122, 56, rot, c, 10.5, 700, ls=2.4)]
        for j, l in enumerate(quebrar(tit, cw - 140, "sans", 700, 15)):
            g.append(t(122, 80 + j * 19, l, 15, TXT, "sans", 700))
        for j, l in enumerate(quebrar(desc, cw - 48, "sans", 400, 13.5)):
            g.append(t(24, 142 + j * 20, l, 13.5, SOFT))
        g.append(t(24, ch - 18, IMPACTO_ONDE, 11, MUT, "mono"))
        g.append('</g>')
        s.append(surgir(.2 + i * .2, "".join(g), 12))
    y, hh = ch + 20, 96
    s.append(f'<g transform="translate(0 {y})">' + cartao(W, hh, ACC2, ".0", ".5") + '</g>')
    p, _ = seq(28, y + 42, [("❯ ", ACC, 700), ("xperiun", TXT, 700), (" --credenciais", MUT, 400)], 14)
    s.append(p)
    s.append(t(28, y + 68, "formação contínua em dados", 12, MUT, "mono"))
    x = W - 28
    for i, (n, r) in reversed(list(enumerate(XPERIUN))):
        nw = max(largura(n, "sans", 800, 30), largura(r.upper(), "mono", 700, 9.5, 2))
        s.append(surgir(.7 + i * .12, t(x, y + 52, n, 30, ACC2, "sans", 800, "end") + caps(x, y + 74, r, MUT, 9.5, 700, "end", 2)))
        x -= nw + 48
    H = y + hh
    svg("impact", W, H, "Conquistas: " + "; ".join(f"{n} {t_} {d}" for n, _, t_, d in IMPACTO)
        + ". Xperiun: " + ", ".join(f"{n} {r}" for n, r in XPERIUN), "\n".join(s))


def trajetoria():
    W, linha = 880, 64
    s = []
    p, _ = seq(28, 42, [("❯ ", ACC, 700), ("git log", TXT, 700), (" --graph --oneline carreira", MUT, 400)], 13.5)
    s.append(p)
    y0 = 84
    s.append(f'<line x1="44" y1="{y0}" x2="44" y2="{y0 + (len(TRAJETORIA)-1)*linha}" stroke="{ACC}" stroke-opacity=".5" stroke-width="2"/>')
    for i, (per, emp, cargo, dest) in enumerate(TRAJETORIA):
        y = y0 + i * linha
        h = hashlib.sha1(emp.encode()).hexdigest()[:7]
        atual = i == 0
        g = []
        if atual:
            g.append(f'<circle cx="44" cy="{y}" r="7" fill="{ACC}"/><circle cx="44" cy="{y}" r="7" fill="none" stroke="{ACC}">'
                     f'<animate attributeName="r" values="7;16" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')
        else:
            g.append(f'<circle cx="44" cy="{y}" r="6" fill="{CARD}" stroke="{ACC}" stroke-width="2"/>')
        partes = [(h, ACC2, 400), ("  ", MUT, 400)]
        if atual: partes += [("(HEAD → atual) ", GRN, 700)]
        p, x = seq(70, y + 5, partes, 13)
        g.append(p)
        g.append(t(x, y + 5.5, emp, 17, TXT, "sans", 800))
        x += largura(emp, "sans", 800, 17) + 12
        g.append(t(x, y + 5.5, cargo, 15, SOFT, "sans", 500))
        g.append(t(W - 28, y + 5, per, 12, MUT, "mono", 400, "end"))
        g.append(t(70 + largura(h + "  ", "mono", 400, 13), y + 27, dest, 13, MUT))
        s.append(surgir(.2 + i * .18, "".join(g), 0))
    H = y0 + (len(TRAJETORIA) - 1) * linha + 54
    svg("journey", W, H, "Trajetória: " + "; ".join(f"{p}: {c} na {e}" for p, e, c, _ in TRAJETORIA),
        cartao(W, H, ACC, ".0", "0") + "\n".join(s))


def mini(tipo, x0, y0):
    """mini-visual decorativo, 120x64."""
    s, base = [], y0 + 64
    ESC = "#3a2531"
    def barra(x, h, cor, ini, larg=14):
        return (f'<rect x="{x}" y="{base-h}" width="{larg}" height="{h}" rx="2" fill="{cor}">'
                + anim("height", 0, h, ini, .8) + anim("y", base, base - h, ini, .8) + '</rect>')
    if tipo == "barras":
        for i, h in enumerate([22, 40, 30, 58, 36, 26]):
            s.append(barra(x0 + i * 20, h, ACC2 if i == 3 else ACC, .3 + i * .08))
    elif tipo == "linha":
        pts = [(x0 + i * 24, base - h) for i, h in enumerate([14, 26, 20, 40, 34, 56])]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        s.append(f'<path d="{d} L{pts[-1][0]},{base} L{x0},{base}Z" fill="{ACC}" fill-opacity=".12"/>')
        s.append(f'<path d="{d}" fill="none" stroke="{ACC}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0">'
                 + anim("stroke-dashoffset", 1, 0, .4, 1.4) + '</path>')
        s.append(f'<circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="3.5" fill="{ACC2}"/>')
    elif tipo == "cascata":
        nivel = 0
        for i, v in enumerate([46, -12, -9, 15, -8]):
            topo = nivel + max(v, 0); nivel += v
            cor = ACC if i == 0 else (GRN if v > 0 else ESC)
            s.append(f'<rect x="{x0+i*20}" y="{base-topo}" width="14" height="{abs(v)}" rx="2" fill="{cor}">'
                     + anim("opacity", 0, 1, .3 + i * .15, .4) + '</rect>')
        s.append(barra(x0 + 100, nivel, ACC2, 1.1))
    elif tipo == "metas":
        for i, (v, m) in enumerate([(44, 50), (56, 48), (38, 46), (60, 52), (48, 50)]):
            s.append(barra(x0 + i * 24, v, GRN if v >= m else ACC, .3 + i * .1))
            s.append(f'<rect x="{x0+i*24-3}" y="{base-m}" width="20" height="2" fill="{TXT}"/>')
    elif tipo == "rosca":
        cx, cy, r, off = x0 + 84, y0 + 32, 26, 0
        for frac, cor in [(.52, ACC), (.3, ACC2), (.18, ESC)]:
            a = f"{frac*100-1.5:.1f} {100-frac*100+1.5:.1f}"
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{cor}" stroke-width="8" pathLength="100" '
                     f'stroke-dasharray="{a}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 {cx} {cy})">'
                     + anim("stroke-dasharray", "0 100", a, .4, .9) + '</circle>')
            off += frac * 100
    elif tipo == "grade":
        for r in range(2):
            for c in range(3):
                on = (r + c) % 3 == 0
                s.append(f'<rect x="{x0+24+c*32}" y="{y0+2+r*31}" width="26" height="25" rx="4" fill="{ACC2 if on else ESC}"/>')
    return "".join(s)


def projeto(slug, nome, cat, selo, desc, chips, tipo, _link):
    W, H = 430, 240
    defs = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
            f'<linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/><stop offset=".5" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>')
    s = [cartao(W, H),
         f'<g clip-path="url(#c)"><rect x="-160" y="0" width="160" height="3" fill="url(#tr)"><animate attributeName="x" values="-160;{W};{W}" keyTimes="0;.6;1" dur="4s" repeatCount="indefinite"/></rect></g>',
         caps(24, 36, cat, ACC, 10.5, 700, ls=2.2),
         t(W - 24, 36, "↗", 15, MUT, "sans", 500, "end"),
         t(24, 72, nome, 25, TXT, "sans", 800)]
    if selo:
        bx = 24 + largura(nome, "sans", 800, 25) + 12
        bw = largura(selo, "mono", 700, 10, 1) + 32
        s.append(f'<rect x="{bx:.1f}" y="53" width="{bw:.1f}" height="22" rx="11" fill="{GRN}" fill-opacity=".12" stroke="{GRN}" stroke-opacity=".5"/>'
                 f'<circle cx="{bx+12:.1f}" cy="64" r="3.5" fill="{GRN}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                 + t(bx + 22, 68, selo, 10, GRN, "mono", 700, ls=1))
    for i, l in enumerate(quebrar(desc, 240, "sans", 400, 14)[:4]):
        s.append(t(24, 104 + i * 21, l, 14, MUT))
    s.append(mini(tipo, 284, 98))
    x = 24
    for c in chips:
        w = largura(c, "mono", 700, 11) + 20
        s.append(f'<rect x="{x:.1f}" y="{H-46}" width="{w:.1f}" height="26" rx="6" fill="{BG}" stroke="{LINE}"/>'
                 + t(x + w / 2, H - 28.5, c, 11, SOFT, "mono", 700, "middle"))
        x += w + 7
    s.append(t(W - 24, H - 28.5, "abrir →", 12, ACC2, "mono", 700, "end"))
    svg("project-" + slug, W, H, f"{nome}: {desc}", "\n".join(s), defs)


def contato():
    W, H = 1200, 210
    defs = (PONTOS + f'<linearGradient id="nm" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC2}"/></linearGradient>'
            f'<radialGradient id="g" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="{ACC}" stop-opacity=".18"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>')
    s = [f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/><rect width="{W}" height="{H}" rx="14" fill="url(#pt)"/><rect width="{W}" height="{H}" rx="14" fill="url(#g)"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>']
    p, _ = seq(0, 0, [("❯ ", ACC, 700), ("echo ", TXT, 700), ("$CONTATO", ACC2, 700)], 15)
    wp = largura("❯ echo $CONTATO", "mono", 700, 15)
    s.append(f'<g transform="translate({(W-wp)/2:.1f} 52)">{p}</g>')
    s.append(surgir(.2, t(W / 2, 112, "Vamos construir algo juntos?", 46, "url(#nm)", "sans", 800, "middle")))
    s.append(surgir(.5, t(W / 2, 148, "Aberta a oportunidades remotas em Power Platform, Data Analytics e automação de processos.", 16, SOFT, anchor="middle")))
    fim = "exit 0 · obrigada pela visita"
    wf = largura(fim, "mono", 400, 12)
    s.append(surgir(.8, t(W / 2 - 8, 184, fim, 12, MUT, "mono", 400, "middle") + cursor_bloco(W / 2 + wf / 2 - 2, 173, 14, ACC, 7)))
    svg("contact", W, H, "Vamos construir algo juntos? Aberta a oportunidades remotas.", "\n".join(s), defs)


def readme():
    cards = "\n".join(f'  <a href="{p[7]}"><img src="profile/project-{p[0]}.svg" width="49%" alt="{e(p[1])}: {e(p[4])}" /></a>' for p in PROJETOS)
    tit = {slug: f'## <img src="profile/title-{slug}.svg" width="880" alt="{n:02d} / {d.capitalize()}" />' for slug, n, _, d in SECOES}
    return f'''<div align="center">

<img src="profile/header.svg" width="100%" alt="{NOME}, {CARGO}" />

<br/>

<a href="{LINKEDIN}"><img src="https://img.shields.io/badge/LINKEDIN-13141c?style=for-the-badge&logo=linkedin&logoColor=fb7185" alt="LinkedIn" /></a>
<a href="{SITE}"><img src="https://img.shields.io/badge/PORTF%C3%93LIO-fb7185?style=for-the-badge&logo=googlechrome&logoColor=0a0a0f" alt="Portfólio" /></a>
<a href="{XP_URL}"><img src="https://img.shields.io/badge/XPERIUN-13141c?style=for-the-badge&logo=bookstack&logoColor=fbbf24" alt="Perfil na Xperiun" /></a>

</div>

{tit["about"]}

<p align="center">
  <img src="profile/about.svg" width="880" alt="{e(SOBRE)}" />
</p>

{tit["impact"]}

<p align="center">
  <img src="profile/impact.svg" width="880" alt="{e('; '.join(f'{n} {t_} {d}' for n, _, t_, d in IMPACTO))}. Na Xperiun: {', '.join(f'{n} {r}' for n, r in XPERIUN)}." />
</p>

{tit["journey"]}

<p align="center">
  <img src="profile/journey.svg" width="880" alt="{e('; '.join(f'{p}: {c} na {emp}' for p, emp, c, _ in TRAJETORIA))}" />
</p>

{tit["projects"]}

<p align="center">
{cards}
</p>

{tit["stack"]}

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,postgres,azure,html,figma,git,github,vscode&theme=dark" alt="Python, PostgreSQL, Azure, HTML, Figma, Git, GitHub e VS Code" />
</p>

◆ **POWER PLATFORM**<br>
<kbd>Power BI</kbd> <kbd>Power Apps</kbd> <kbd>Power Automate</kbd> <kbd>Copilot Studio</kbd> <kbd>AI Builder</kbd> <kbd>Dataverse</kbd> <kbd>Canvas e Model-Driven Apps</kbd> <kbd>Conectores personalizados</kbd>

◆ **LINGUAGENS E DADOS**<br>
<kbd>DAX</kbd> <kbd>SQL</kbd> <kbd>Python</kbd> <kbd>M Language</kbd> <kbd>Power Query</kbd> <kbd>JSON</kbd> <kbd>XML</kbd>

◆ **MODELAGEM E ARQUITETURA**<br>
<kbd>Star Schema</kbd> <kbd>ETL</kbd> <kbd>Modelagem de dados</kbd> <kbd>Governança de dados</kbd> <kbd>RPA</kbd>

◆ **CLOUD E FERRAMENTAS**<br>
<kbd>Azure DevOps</kbd> <kbd>SharePoint</kbd> <kbd>APIs REST</kbd> <kbd>Microsoft 365</kbd> <kbd>Looker Studio</kbd> <kbd>Figma</kbd>

{tit["activity"]}

<p align="center">
  <img src="profile/stats.svg" width="880" alt="Estatísticas do GitHub" />
</p>
<p align="center">
  <img src="profile/languages.svg" width="880" alt="Linguagens mais usadas nos repositórios" />
</p>
<p align="center">
  <img src="profile/heatmap.svg" width="880" alt="Contribuições no último ano" />
</p>
<p align="center">
  <img src="profile/heatmap-3d.svg" width="880" alt="Contribuições no último ano em 3D: a altura de cada dia mostra quantas contribuições houve" />
</p>

<div align="center">

<br/>

<a href="{LINKEDIN}"><img src="profile/contact.svg" width="100%" alt="Vamos construir algo juntos? Aberta a oportunidades remotas em Power Platform, Data Analytics e automação de processos." /></a>

<br/><br/>

<a href="{LINKEDIN}">LinkedIn</a> ·
<a href="{SITE}">Portfólio</a> ·
<a href="{XP_URL}">Xperiun</a> ·
<a href="https://github.com/nasugiyama?tab=repositories">Repositórios</a>

</div>
'''


if __name__ == "__main__":
    cabecalho()
    for slug, n, cmd, dica in SECOES:
        titulo(slug, n, cmd, dica)
    sobre(); impacto(); trajetoria()
    for p in PROJETOS: projeto(*p)
    contato()
    with open(os.path.join(RAIZ, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme())
    print("ok: partes fixas e README gerados")

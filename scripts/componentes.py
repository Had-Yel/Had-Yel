"""Componentes editoriais originais do portfólio em SVG."""

from visual import THEME, config, lines, panel, svg, text

BG, PANEL, BORDER, INK, MUTED, VIOLET, CYAN = (
    THEME[key] for key in ("fundo", "painel", "borda", "texto", "suave", "violeta", "ciano")
)
BRAND_ICONS = config("icones")

PICTOGRAMS = {
    "linkedin": "M4 9v11M4 5h.01M9 20V9m0 4a4 4 0 0 1 8 0v7",
    "pdf": "M6 2h8l4 4v16H6Zm8 0v5h4M9 12h6m-6 4h6",
    "projetos": "M2 19V5h7l2 3h11v11Z",
    "github": "M8 6 2 12l6 6m8-12 6 6-6 6M14 4l-4 16",
    "rede": "M2 8 12 2l10 6v8l-10 6-10-6Zm0 0 10 6 10-6m-10 6v8",
    "camadas": "M2 7 12 2l10 5-10 5Zm0 5 10 5 10-5m-20 5 10 5 10-5",
    "infra": "M3 3h18v7H3Zm0 11h18v7H3ZM6 6.5h2m-2 11h2",
    "agent": "M4 8h16v11H4Zm8-4v4m-4 4h.01m8-.01h.01M9 16h6",
    "route": "M5 5h5m4 0h5M5 19h5m4 0h5M9 5c7 0 7 14 0 14",
    "shield": "M12 2 21 6v6c0 5-5 8-9 10-4-2-9-5-9-10V6Zm-4 10 3 3 5-6",
    "check": "m5 12 5 5 9-10",
    "arrow": "M5 12h14m-6-6 6 6-6 6",
}

REVEAL = """
.enter {animation: enter .68s cubic-bezier(.2,.7,.25,1) backwards;}
.later {animation-delay:.19s;}
@keyframes enter {from{opacity:.18;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
"""

CARD_MOTION = """
.sweep {animation:sweep 4.8s ease-in-out 2 backwards;}
@keyframes sweep {0%{transform:translateX(-136px)}65%,100%{transform:translateX(900px)}}
"""


def icon(key, x, y, color, size=24):
    transform = f'transform="translate({x} {y}) scale({size / 24})"'
    if key in BRAND_ICONS:
        return f'<path {transform} fill="{color}" d="{BRAND_ICONS[key]}"/>'
    return (
        f'<path {transform} d="{PICTOGRAMS[key]}" fill="none" stroke="{color}" '
        'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def surface(width, height, accent):
    return (
        '<defs><radialGradient id="surface" cx=".98" cy="0" r=".95">'
        f'<stop stop-color="{accent}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/>'
        '</radialGradient></defs>'
        + panel(height, width)
        + f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="15" fill="url(#surface)"/>'
    )


def flow(x, y, compact):
    width = 288 if not compact else 398
    labels = (
        ("projetos", "Entender o processo", "Requisitos B2B"),
        ("agent", "Conectar agentes e APIs", "Software, IA e dados"),
        ("check", "Validar e sustentar", "Testes e revisão humana"),
    )
    if compact:
        return (
            f'<g transform="translate({x} {y})">'
            f'<rect width="{width}" height="55" rx="11" fill="{BG}" fill-opacity=".75" stroke="{BORDER}"/>'
            + text(15, 33, "Processos", 17, INK, weight=700)
            + icon("arrow", 115, 18, VIOLET, 18)
            + text(149, 33, "Integrações", 17, INK, weight=700)
            + icon("arrow", 259, 18, CYAN, 18)
            + text(291, 33, "Validação", 17, INK, weight=700) + "</g>"
        )
    body = (
        f'<g transform="translate({x} {y})">'
        f'<rect width="{width}" height="236" rx="13" fill="{BG}" fill-opacity=".8" stroke="{BORDER}"/>'
        + text(18, 28, "DO REQUISITO À ENTREGA", 12, MUTED, mono=True, weight=700, tracking="1.25")
        + f'<path d="M41 60v136" stroke="{BORDER}" stroke-width="2"/>'
        + f'<path class="scan" d="M41 60v136" stroke="{CYAN}" stroke-width="2" stroke-dasharray="20 136"/>'
    )
    for index, (key, title, subtitle) in enumerate(labels):
        top = 44 + index * 62
        accent = [VIOLET, CYAN, THEME["menta"]][index]
        body += (
            f'<rect x="18" y="{top}" width="252" height="51" rx="9" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<rect x="28" y="{top+10}" width="27" height="27" rx="6" fill="{accent}" fill-opacity=".12"/>'
            + icon(key, 33, top+15, accent, 17)
            + text(68, top+21, title, 16, INK, weight=700)
            + text(68, top+39, subtitle, 13, MUTED)
        )
    return body + "</g>"


def hero(profile, compact=False):
    width, height = (458, 338) if compact else (880, 320)
    x = 29 if compact else 39
    name = profile["nome"].rsplit(" ", 1)
    title = profile["cargo"]
    scale = 48 if compact else 59
    role_size = 24 if compact else 27
    meta = "@" + profile["usuario"] + "  /  " + profile["local"]
    definitions = f"""
<defs>
  <linearGradient id="back" x2="1" y2="1">
    <stop stop-color="{THEME["violetaProfundo"]}"/><stop offset=".62" stop-color="{BG}"/>
    <stop offset="1" stop-color="{THEME["cianoProfundo"]}"/>
  </linearGradient>
  <linearGradient id="name">
    <stop stop-color="{INK}"/><stop offset=".45" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">
    <circle cx="3" cy="3" r=".9" fill="{VIOLET}" opacity=".25"/>
  </pattern>
  <clipPath id="frame"><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="15"/></clipPath>
</defs>
"""
    body = definitions + panel(height, width, "url(#back)")
    body += (
        f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="url(#dots)" opacity=".46"/>'
        f'<path d="M{width-235} 0l96 0 139 139v42ZM{width-58} 0h58v58Z" fill="{VIOLET}" opacity=".085"/>'
        f'<path d="M0 {height-25}H{width}" fill="none" stroke="{VIOLET}" stroke-opacity=".13"/>'
        f'<path class="rail" d="M0 {height-25}H{width}" fill="none" stroke="{CYAN}" stroke-width="2" '
        'stroke-dasharray="100 1120" opacity=".65"/></g>'
    )
    body += (
        f'<circle cx="{x+4}" cy="39" r="4" fill="{CYAN}"/>'
        + text(x+16, 44, meta, 14 if compact else 15, MUTED, mono=True)
        + '<g class="enter">'
        + text(x, 112, name[0], scale, INK, weight=800)
        + text(x, 169, name[1], scale + 4, "url(#name)", weight=800)
        + f'<path d="M{x} 190h71m6 0h24" stroke="{VIOLET}" stroke-width="3" stroke-linecap="round"/>'
        + text(x, 226, title, role_size, INK, weight=700)
        + "</g>"
    )
    if compact:
        body += flow(x, 248, True)
    else:
        body += text(x, 261, "Software  /  IA aplicada  /  Automação  /  Integrações", 16, CYAN, weight=600)
        body += '<g class="enter later">' + flow(552, 33, False) + "</g>"
    motion = REVEAL + """
.rail {animation: rail 5s linear 3;}
.scan {animation: scan 3.8s ease-in-out 3;}
@keyframes rail {from{stroke-dashoffset:100}to{stroke-dashoffset:-1080}}
@keyframes scan {from{stroke-dashoffset:20}to{stroke-dashoffset:-136}}
"""
    return svg(f'{profile["nome"]} | {title}', height, body, width, motion)


def section_title(label, number, accent):
    width, height = 480, 57
    body = (
        surface(width, height, accent)
        + f'<rect x="13" y="13" width="42" height="31" rx="7" fill="{accent}" fill-opacity=".15"/>'
        + text(34, 34, f"{number:02d}", 16, accent, weight=700, mono=True, anchor="middle")
        + text(69, 36, label, 24, INK, weight=740)
        + f'<path d="M447 34l5-5 5 5m0-4 5-5 5 5" stroke="{accent}" stroke-width="1.3" opacity=".6"/>'
    )
    return svg(label, height, body, width)


def button(label, glyph, width, primary=False):
    height = 44
    fill = VIOLET if primary else PANEL
    ink = "#160f25" if primary else INK
    body = (
        f'<rect x=".5" y=".5" width="{width-1}" height="43" rx="9" fill="{fill}" '
        f'stroke="{VIOLET if primary else BORDER}"/>'
        + icon(glyph, 10, 12, ink if primary else CYAN, 19)
        + text(37, 28, label, 15, ink, weight=730)
        + icon("arrow", width-23, 14, ink if primary else MUTED, 15)
    )
    return svg(label, height + 5, body, width)


def project_card(project, wide=False):
    accent = THEME[project["acento"]]
    width, height = (880, 211) if wide else (414, 273)
    cols = 70 if wide else 45
    stage = project["etapa"]
    label = "Ver repositório público" if project.get("link") else "Ver visão geral"
    body = (
        surface(width, height, accent)
        + f'<rect class="sweep" y="1" width="124" height="2" rx="1" fill="{accent}" fill-opacity=".84"/>'
        + f'<rect x="20" y="17" width="31" height="31" rx="7" fill="{accent}" fill-opacity=".17"/>'
        + icon(project["tema"], 25, 22, accent, 21)
        + text(62, 37, stage, 14, accent, mono=True, weight=700)
        + text(20, 83, project["nome"], 32, INK, weight=800)
        + lines(20, 114, project["resumo"], columns=cols, step=21, size=16, color=MUTED)
    )
    stack = project["tecnologias"]
    parts = [stack] if wide else [stack[:4], stack[4:]]
    for index, part in enumerate(parts):
        if part:
            y = height - 70 + 20 * index
            body += text(20, y if not wide else height - 44, "  ·  ".join(part), 13, accent, weight=650)
    body += text(width-47, height-19, label, 14, INK, anchor="end", weight=750)
    body += icon("arrow", width-39, height-32, accent, 17)
    if wide:
        body += (
            '<g transform="translate(739 58)">'
            f'<circle cx="47" cy="47" r="46" fill="none" stroke="{accent}" stroke-opacity=".22"/>'
            f'<circle cx="47" cy="47" r="34" fill="{accent}" fill-opacity=".08"/>'
            + icon(project["tema"], 27, 27, accent, 40)
            + "</g>"
        )
    return svg(project["nome"] + " | " + stage, height + 8, body, width, CARD_MOTION)


def skill_card(group):
    width, height = 414, 194
    accent = THEME[group["acento"]]
    body = surface(width, height, accent) + text(20, 34, group["grupo"], 22, INK, weight=750)
    for col, (glyph, label) in enumerate(group["icones"]):
        x = 20 + col*97
        body += (
            f'<rect x="{x}" y="53" width="83" height="43" rx="8" fill="{BG}" stroke="{BORDER}"/>'
            + icon(glyph, x + 30, 62, accent, 23)
            + text(x+41, 119, label, 14, INK, anchor="middle", weight=700)
        )
    body += lines(20, 148, " · ".join(group["itens"]), columns=49, step=18, size=14, color=MUTED)
    caption = group["grupo"] + " | " + ", ".join(label for _, label in group["icones"])
    return svg(caption, height + 8, body, width)


def footer(profile):
    height = 112
    body = (
        surface(880, height, VIOLET)
        + f'<path d="M0 81C154 79 228 54 374 79S602 112 880 80" stroke="{VIOLET}" '
          'stroke-opacity=".18" stroke-width="2" fill="none"/>'
        + f'<path class="footer-line" d="M0 87C154 88 228 61 374 85S602 117 880 86" stroke="{CYAN}" '
          'stroke-opacity=".4" stroke-width="2" stroke-dasharray="83 1080" fill="none"/>'
        + text(29, 46, profile["nome"], 25, INK, weight=750)
        + text(29, 75, "@" + profile["usuario"] + "  ·  " + profile["local"], 16, MUTED, mono=True)
        + icon("rede", 800, 30, CYAN, 47)
    )
    motion = """
.footer-line {animation: rail 5s linear 3;}
@keyframes rail {from{stroke-dashoffset:90}to{stroke-dashoffset:-925}}
"""
    return svg(profile["nome"] + " | " + profile["local"], height, body, css=motion)

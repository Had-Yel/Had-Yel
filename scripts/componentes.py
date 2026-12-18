"""Componentes editoriais originais do portfólio em SVG."""

from visual import THEME, config, lines, panel, svg, text

BG, PANEL, BORDER, INK, MUTED, VIOLET, CYAN = (
    THEME[key] for key in ("fundo", "painel", "borda", "texto", "suave", "violeta", "ciano")
)
BRAND_ICONS = config("icones")
COLOR_ICONS = config("icones-devicon")

PICTOGRAMS = {
    "spark": "M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5Z",
    "books": "M3 4h7l2 3 2-3h7v15h-7l-2 2-2-2H3Zm9 3v14",
    "console": "M2 4h20v16H2Zm4 5 3 3-3 3m6 0h5",
    "blocks": "M3 3h7v7H3Zm11 0h7v7h-7ZM3 14h7v7H3Zm11 0h7v7h-7Z",
    "repeat": "M4 11V6h14l-3-3M20 13v5H6l3 3",
    "network": "M12 4v5m0 0-8 5m8-5 8 5M9 2h6v5H9ZM1 14h6v6H1Zm16 0h6v6h-6Z",
    "person": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4 21a8 8 0 1 1 16 0",
    "contacts": "M3 5h18v14H3Zm7 6a2 2 0 1 0-4 0 2 2 0 1 0 4 0ZM6 16h4m4-5h3m-3 4h3",
    "chat": "M3 4h18v13H10l-5 4v-4H3Zm5 7h.01m4 0h.01m4 0h.01",
    "plug": "M8 3v6m8-6v6M5 9h14v3a7 7 0 0 1-7 7v3m-7-10a7 7 0 0 0 7 7",
    "key": "M10 13a5 5 0 1 1 4-4l7 7v4h-4v-3h-3Z",
    "bidirectional": "M3 7h17l-4-4m5 14H4l4 4",
    "database": "M3 6c0-2 4-4 9-4s9 2 9 4-4 4-9 4-9-2-9-4Zm0 0v12c0 2 4 4 9 4s9-2 9-4V6M3 12c0 2 4 4 9 4s9-2 9-4",
    "bolt": "m14 2-9 12h6l-1 8 9-12h-6Z",
    "radar": "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Zm0-5a5 5 0 1 0 0-10 5 5 0 0 0 0 10Zm0-5 7-7",
    "search": "M10 17a7 7 0 1 0 0-14 7 7 0 0 0 0 14Zm5-2 6 6",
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

MOTION_LAYERS = """
@media(prefers-reduced-motion:reduce){.motion-layer{display:none}.focus-cycle{clip-path:none}}
"""


def icon(key, x, y, color, size=24):
    transform = f'transform="translate({x} {y}) scale({size / 24})"'
    if key in COLOR_ICONS:
        logo = COLOR_ICONS[key]
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{logo["viewBox"]}">'
            f'{logo["body"]}</svg>'
        )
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
        + f'<path d="M253 65v136" stroke="{BORDER}" stroke-width="1.5"/>'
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
            + f'<circle cx="251" cy="{top+25}" r="3.5" fill="{accent}" opacity=".65"/>'
            + f'<circle class="motion-layer" cx="251" cy="{top+25}" r="7" fill="{accent}" opacity="0">'
            + f'<animate attributeName="opacity" values="0;.64;0;0" keyTimes="0;.15;.35;1" '
            + f'begin="{index * 1.2}s" dur="3.6s" repeatCount="indefinite"/></circle>'
        )
    return body + "</g>"


def hero(profile, compact=False):
    width, height = (458, 366) if compact else (880, 320)
    x = 29 if compact else 39
    first, surname = profile["nomePainel"].rsplit(" ", 1)
    title = profile["cargo"]
    scale = 50 if compact else 63
    meta = "@" + profile["usuario"] + "  /  " + profile["local"]
    gold, peach, mint = (THEME[key] for key in ("dourado", "laranja", "menta"))
    definitions = f"""
<defs>
  <linearGradient id="back" x2="1" y2="1">
    <stop stop-color="{THEME["violetaProfundo"]}"/><stop offset=".62" stop-color="{BG}"/>
    <stop offset="1" stop-color="{THEME["cianoProfundo"]}"/>
  </linearGradient>
  <linearGradient id="name">
    <stop stop-color="{INK}"/><stop offset=".48" stop-color="{VIOLET}"/>
    <stop offset="1" stop-color="{CYAN}">
      <animate attributeName="stop-color" values="{CYAN};{mint};{gold};{peach};{CYAN}"
               dur="11s" repeatCount="indefinite"/>
    </stop>
  </linearGradient>
  <linearGradient id="signal">
    <stop stop-color="{VIOLET}" stop-opacity="0"/><stop offset=".50" stop-color="{VIOLET}"/>
    <stop offset=".78" stop-color="{CYAN}"/><stop offset="1" stop-color="{gold}" stop-opacity="0"/>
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
        f'<path d="M0 {height-25}H{width}" fill="none" stroke="{VIOLET}" stroke-opacity=".21"/>'
        f'<rect class="motion-layer" y="{height-26}" width="272" height="3" x="-272" fill="url(#signal)">'
        f'<animate attributeName="x" values="-272;{width};{width}" keyTimes="0;.85;1" dur="5.4s" repeatCount="indefinite"/>'
        "</rect></g>"
    )
    body += (
        f'<circle cx="{x+4}" cy="39" r="4" fill="{CYAN}"/>'
        + text(x+16, 44, meta, 14 if compact else 15, MUTED, mono=True)
        + '<g class="enter">'
        + text(x, 115, first, scale, INK, weight=800)
        + text(x, 172, surname, scale + 7, "url(#name)", weight=800)
        + f'<path d="M{x} 193h71" stroke="{VIOLET}" stroke-width="3" stroke-linecap="round"/>'
        + f'<path d="M{x+79} 193h26" stroke="{gold}" stroke-width="3" stroke-linecap="round"/>'
        + text(x, 228, title, 24 if compact else 27, INK, weight=700)
        + "</g>"
        + animated_focus(x, 260)
    )
    if compact:
        body += flow(x, 277, True)
    else:
        body += '<g class="enter later">' + flow(552, 33, False) + "</g>"
    return svg(f'{profile["nomePainel"]} | {title}', height, body, width, REVEAL + MOTION_LAYERS)


def animated_focus(x, y):
    points = [
        ("Arquitetura de software", "dourado", "1;1;0;0;1", "0;.29;.333;.977;1"),
        ("Inteligência artificial aplicada", "ciano", "0;0;1;1;0;0", "0;.333;.362;.623;.666;1"),
        ("Automação e integrações", "menta", "0;0;1;1;0", "0;.666;.695;.977;1"),
    ]
    body = text(x, y, "›", 22, THEME["dourado"], weight=700)
    body += (
        '<defs><clipPath id="focus-reveal">'
        f'<rect x="{x+23}" y="{y-20}" width="0" height="26">'
        '<animate attributeName="width" values="0;342;342" keyTimes="0;.32;1" '
        'dur="3s" repeatCount="indefinite"/>'
        '</rect></clipPath></defs>'
        '<g class="focus-cycle" clip-path="url(#focus-reveal)">'
    )
    for index, (label, color, values, times) in enumerate(points):
        body += (
            f'<g opacity="{int(index == 0)}">'
            f'<animate attributeName="opacity" values="{values}" keyTimes="{times}" '
            'dur="9s" repeatCount="indefinite"/>'
            + text(x+23, y, label, 17, THEME[color], weight=700)
            + "</g>"
        )
    return body + "</g>"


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
    accent = THEME[{"linkedin": "ciano", "pdf": "dourado", "projetos": "violeta", "github": "menta"}[glyph]]
    fill = "url(#button)"
    ink = "#160f25" if primary else INK
    background = THEME["laranja"] if primary else PANEL
    body = (
        f'<defs><linearGradient id="button"><stop stop-color="{accent}" stop-opacity="{1 if primary else .22}"/>'
        f'<stop offset="1" stop-color="{background}"/></linearGradient></defs>'
        f'<rect x=".5" y=".5" width="{width-1}" height="43" rx="9" fill="{PANEL}" stroke="{accent}" stroke-opacity=".60"/>'
        f'<rect x="1" y="1" width="{width-2}" height="42" rx="8" fill="{fill}"/>'
        + icon(glyph, 10, 12, ink if primary else accent, 19)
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
        + f'<path d="M17 1H{width-17}" stroke="{accent}" stroke-opacity=".35"/>'
        + f'<path class="motion-layer" d="M17 1H{width-17}" stroke="{accent}" stroke-width="2" stroke-dasharray="79 {width}">'
          f'<animate attributeName="stroke-dashoffset" values="79;-{width};-{width}" keyTimes="0;.77;1" '
          'dur="5.6s" repeatCount="indefinite"/></path>'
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
    return svg(project["nome"] + " | " + stage, height + 8, body, width, MOTION_LAYERS)


def skill_card(group, rows):
    width, height = 414, 75 + rows * 62
    accent = THEME[group["acento"]]
    label_size = 19 if len(group["grupo"]) > 28 else 22
    body = surface(width, height, accent) + text(19, 35, group["grupo"], label_size, INK, weight=760)
    for index, (glyph, label, color, context) in enumerate(group["icones"]):
        x, y = 15 + (index % 2) * 193, 54 + (index // 2) * 62
        body += (
            f'<rect x="{x}" y="{y}" width="189" height="55" rx="9" fill="{BG}" stroke="{BORDER}"/>'
            f'<rect x="{x+6}" y="{y+8}" width="39" height="39" rx="8" fill="{color}" fill-opacity=".16"/>'
            + icon(glyph, x + (9 if glyph == "oracle" else 13), y + (11 if glyph == "oracle" else 15),
                   color, 33 if glyph == "oracle" else 25)
            + lines(x+52, y+18, label, columns=16, step=14, size=15, color=INK, weight=710)
            + text(x+52, y+46, context, 12, MUTED)
        )
    if group.get("nota"):
        y = 69 + ((len(group["icones"])+1)//2) * 62
        body += lines(19, y+1, group["nota"], columns=47, step=21, size=16, color=MUTED)
    caption = group["grupo"] + " | " + ", ".join(
        f"{label} ({context})" for _, label, _, context in group["icones"]
    )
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
.footer-line {animation: rail 6s linear infinite;}
@keyframes rail {from{stroke-dashoffset:90}to{stroke-dashoffset:-925}}
"""
    return svg(profile["nome"] + " | " + profile["local"], height, body, css=motion)

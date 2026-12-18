"""Gera o README, as páginas do portfólio e seus SVGs editoriais."""

import argparse
from html import escape

from componentes import button, footer, hero, icon, project_card, section_title, skill_card, surface
from visual import THEME, config, svg, text, write_text

ASSETS = "assets/perfil"
PDF = "docs/curriculo-hadyel-oliveira.pdf"
DOBLA = "docs/ecossistema-dobla.md"
SECTIONS = [
    ("sobre-mim", "Sobre mim", "violeta"),
    ("experiencia", "Experiência e formação", "dourado"),
    ("projetos-autorais", "Ecossistema DÔBLA", "laranja"),
    ("casos-profissionais", "Projetos profissionais", "menta"),
    ("tecnologias", "Tecnologias", "violeta"),
    ("atividade-no-github", "Atividade no GitHub", "ciano"),
    ("contato", "Contato e currículo", "rosa"),
]
BUTTONS = {
    "linkedin": ("LinkedIn", "linkedin", 129, False),
    "curriculo": ("Currículo em PDF", "pdf", 197, True),
    "projetos": ("Projetos", "projetos", 129, False),
    "github": ("Repositórios", "github", 150, False),
}


def image(file, alt, width):
    return f'<img src="{escape(file, quote=True)}" width="{width}" alt="{escape(alt, quote=True)}" />'


def link(href, content):
    return f'<a href="{escape(href, quote=True)}">{content}</a>'


def row(*children):
    return '<p align="center">\n' + "\n".join(children) + "\n</p>"


def picture(file, mobile, alt):
    content = image(file, alt, 880)
    return f'<picture><source media="(max-width: 600px)" srcset="{mobile}" />{content}</picture>'


def navigation(profile, buttons):
    links = {
        "linkedin": profile["linkedin"],
        "curriculo": PDF,
        "projetos": "#projetos-autorais",
        "github": f'https://github.com/{profile["usuario"]}?tab=repositories',
    }
    return row(*(link(links[key], image(
        f"{ASSETS}/botao-{key}.svg", BUTTONS[key][0], BUTTONS[key][2]
    )) for key in buttons))


def section(index):
    slug, title, _ = SECTIONS[index]
    return [f'<a name="{slug}"></a>', "", f"## {image(f'{ASSETS}/secao-{slug}.svg', title, 480)}", ""]


def cases_markdown(cases):
    lines = []
    for case in cases:
        lines += [
            f'<details>\n<summary><strong>{escape(case["titulo"])}</strong></summary>',
            "", f'**Problema.** {case["problema"]}',
            "", f'**Solução e integrações.** {case["solucao"]}',
            "", f'**Minha participação.** {case["participacao"]}',
        ]
        if case.get("evidencia"):
            lines += ["", f'**Evidência.** {case["evidencia"]}']
        lines += ["", "</details>", ""]
    return lines


def ecosystem_page(profile):
    lines = [
        "<!-- Gerado a partir de config/perfil.json. -->", "",
        "# Ecossistema DÔBLA", "",
        "DÔBLA reúne uma aplicação para coordenar agentes, um método para estruturar projetos e um laboratório para experimentar serviços de infraestrutura.",
    ]
    for project in profile["projetos"]:
        lines += [
            "", f'<a name="{escape(project["id"], quote=True)}"></a>', "", f'## {project["nome"]}', "",
            f'**{project["etapa"]}** · {project["chamada"]}', "",
            project["resumo"], "",
            "**Tecnologias e práticas**<br />" + ", ".join(project["tecnologias"]),
        ]
        if project.get("link"):
            lines += ["", f'[Acessar a versão pública]({project["link"]})']
    return "\n".join([*lines, "", "[Voltar ao portfólio](../README.md#projetos-autorais)", ""])


def project_link(project, width):
    url = project.get("link", f'{DOBLA}#{project["id"]}')
    alt = f'{project["nome"]} · {project["etapa"]}. {project["resumo"]}'
    file = f'{ASSETS}/{project["id"]}.svg'
    if width == 880:
        return link(url, picture(file, f'{ASSETS}/{project["id"]}-mobile.svg', alt))
    return link(url, image(file, alt, width))


def profile_markdown(profile):
    slug = profile["usuario"]
    banner_alt = f'{profile["nomePainel"]}, {profile["cargo"]}'
    lines = [
        "<!-- Gerado por scripts/gerar_perfil.py a partir de config/perfil.json. -->",
        "",
        row(picture(f"{ASSETS}/cabecalho-animado.svg", f"{ASSETS}/cabecalho-animado-mobile.svg", banner_alt)),
        "",
        navigation(profile, ("linkedin", "curriculo", "projetos")),
        "",
        *section(0),
        profile["sobre"],
        "",
        picture(f"{ASSETS}/atuacao.svg", f"{ASSETS}/atuacao-mobile.svg",
                "Agentes de IA, automação B2B e engenharia de software"),
        "",
        *section(1),
    ]
    for role in profile["experiencia"]:
        mode = " · " + role["modelo"] if role.get("modelo") else ""
        lines += [f'**{role["titulo"]}** <sub>{role["periodo"]}{mode}</sub><br />', role["resumo"], ""]
    lines += ["### Formação", ""]
    lines.extend(f'- **{item["titulo"]}**. {item["detalhe"]}' for item in profile["formacao"])
    lines += ["", "**Idiomas** · " + " · ".join(profile["idiomas"]), "", *section(2)]
    lines += [
        "Um ambiente para coordenar agentes, um framework para orientar projetos e um laboratório de serviços remotos.",
        "",
    ]
    main_project, *projects = profile["projetos"]
    lines += [row(project_link(main_project, 880)), ""]
    for start in range(0, len(projects), 2):
        lines += [row(*(project_link(project, 404) for project in projects[start:start+2])), ""]
    lines += [*section(3), "Estudos de caso anonimizados sobre soluções B2B, da definição do problema à entrega.", ""]
    lines += cases_markdown(profile["casos"])
    lines += section(4)
    groups = profile["tecnologias"]
    for start in range(0, len(groups), 2):
        items = []
        for group in groups[start:start+2]:
            alt = group["grupo"] + " · " + ", ".join(
                f"{label} ({context})" for _, label, _, context in group["icones"]
            )
            items.append(image(f'{ASSETS}/stack-{group["id"]}.svg', alt, 404))
        lines += [row(*items), ""]
    lines += [
        "**Prática de trabalho**", "",
        *[f"- {item}" for item in profile["atuacao"]],
        "",
        "Em infraestrutura, tenho prática com Oracle Cloud e conhecimentos teóricos de AWS, Azure e Google Cloud.",
        "",
        *section(5),
        "Atividade pública e privada agregada dos últimos 365 dias. "
        "A distribuição de linguagens usa apenas os repositórios públicos próprios, incluindo o portfólio.",
    ]
    lines += ["", picture("assets/github/resumo.svg", "assets/github/resumo-mobile.svg",
                         "Totais de contribuições e estatísticas de repositórios públicos")]
    for asset, alt in [
        ("calendario", "Contribuições por dia, em calendário"),
        ("calendario-3d", "Calendário em 3D, com a altura de cada célula indicando intensidade"),
        ("historico", "Histórico de contribuições por mês"),
        ("linguagens", "Linguagens por volume de código nos repositórios públicos próprios"),
    ]:
        lines += ["", image(f"assets/github/{asset}.svg", alt, 880)]
    lines += [
        "", f"[Ver atividade no GitHub](https://github.com/{slug}#contribution-activity)",
        "", *section(6), profile["disponibilidade"], "",
        navigation(profile, ("linkedin", "curriculo", "github")), "",
        image(f"{ASSETS}/rodape.svg", f'{profile["nome"]} · {profile["local"]}', 880), "",
    ]
    return "\n".join(lines)


def overview(compact):
    cards = [
        ("agent", "Agentes de IA", "RAG, memória e supervisão", "violeta"),
        ("route", "Automação B2B", "CRM, APIs e eventos", "ciano"),
        ("github", "Software e dados", "Arquitetura, testes e sustentação", "menta"),
    ]
    width, height = (458, 224) if compact else (880, 104)
    body = surface(width, height, THEME["ciano"])
    for index, (glyph, title, subtitle, key) in enumerate(cards):
        x, y = (22, 16 + index * 66) if compact else (22 + index * 286, 23)
        accent = THEME[key]
        body += (
            f'<rect x="{x}" y="{y+7}" width="38" height="38" rx="9" fill="{accent}" fill-opacity=".13"/>'
            + icon(glyph, x+9, y+16, accent, 20)
            + text(x+51, y+22, title, 20, weight=740)
            + text(x+51, y+43, subtitle, 14, THEME["suave"])
        )
    return svg("Agentes de IA, automação B2B e software", height, body, width)


def build(profile):
    files = {
        "README.md": profile_markdown(profile),
        DOBLA: ecosystem_page(profile),
        f"{ASSETS}/cabecalho-animado.svg": hero(profile),
        f"{ASSETS}/cabecalho-animado-mobile.svg": hero(profile, compact=True),
        f"{ASSETS}/atuacao.svg": overview(False),
        f"{ASSETS}/atuacao-mobile.svg": overview(True),
        f"{ASSETS}/rodape.svg": footer(profile),
    }
    for index, (slug, label, accent) in enumerate(SECTIONS, 1):
        files[f"{ASSETS}/secao-{slug}.svg"] = section_title(label, index, THEME[accent])
    for slug, (label, glyph, width, primary) in BUTTONS.items():
        files[f"{ASSETS}/botao-{slug}.svg"] = button(label, glyph, width, primary)
    for index, project in enumerate(profile["projetos"]):
        files[f'{ASSETS}/{project["id"]}.svg'] = project_card(project, wide=index == 0)
        if index == 0:
            files[f'{ASSETS}/{project["id"]}-mobile.svg'] = project_card(project)
    groups = profile["tecnologias"]
    for start in range(0, len(groups), 2):
        pair = groups[start:start+2]
        rows = max((len(group["icones"])+1)//2 for group in pair)
        for group in pair:
            files[f'{ASSETS}/stack-{group["id"]}.svg'] = skill_card(group, rows)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica se os arquivos gerados estão atualizados.")
    args = parser.parse_args()
    for file, content in build(config("perfil")).items():
        write_text(file, content, args.check)


if __name__ == "__main__":
    main()

"""Gera o README e os SVGs editoriais a partir dos arquivos de configuração."""

import argparse
from html import escape

from visual import THEME, config, panel, svg, text, write_text

ASSETS = "assets/perfil"
VIOLET, CYAN, MUTED = (THEME[key] for key in ("violeta", "ciano", "suave"))

PICTOGRAMS = {
    "rede": '<path d="M0 12 22 0 44 12 22 25ZM0 12v19l22 13 22-13V12M22 25v19"/>',
    "camadas": '<path d="M0 12 22 0 44 12 22 25ZM0 22l22 13 22-13M0 31l22 13 22-13"/>',
    "infra": '<rect x="1" y="3" width="42" height="15" rx="3"/>'
             '<rect x="1" y="24" width="42" height="15" rx="3"/>'
             '<path d="M8 10h2m4 0h2M8 31h2m4 0h2"/>',
}


def banner(profile):
    height = 240
    name, title = profile["nome"], profile["cargo"]
    bg = THEME["fundo"]
    ornament = (
        '<path d="M646 61 726 25l85 36v89l-85 44-80-44Z"/>'
        '<path d="M646 61l80 41 85-41M726 102v92M687 82V43m80 39V43'
        'M687 82l39-18 41 18v47l-41 21-39-21Zm0 47-41 21m121-21 44 21"/>'
        '<circle cx="726" cy="102" r="4" fill="currentColor"/>'
    )
    detail = (
        f'<path d="M704 101l22 11 22-11m-22 11v22M739 148l29-15" '
        f'fill="none" stroke="{CYAN}" opacity=".75" stroke-width="2"/>'
    )
    body = f"""
<defs>
  <linearGradient id="bg"><stop stop-color="{bg}"/><stop offset="1" stop-color="{THEME["painel"]}"/></linearGradient>
  <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1" fill="{VIOLET}" opacity=".18"/>
  </pattern>
</defs>
<style>
  .pulse {{ animation: pulse 4s ease-in-out 3; }}
  .signal {{ stroke-dasharray: 8 210; animation: signal 4s ease-out 3; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: .45 }} 46% {{ opacity: .95 }} }}
  @keyframes signal {{ from {{ stroke-dashoffset: 0 }} to {{ stroke-dashoffset: -218 }} }}
  @media (prefers-reduced-motion: reduce) {{ .pulse, .signal {{ animation: none }} }}
</style>
<rect x=".5" y=".5" width="879" height="239" rx="18" fill="url(#bg)" stroke="{THEME["borda"]}"/>
<rect x="623" y="14" width="240" height="173" rx="18" fill="url(#dots)"/>
<path d="M32 212H848M32 28h62" stroke="{VIOLET}" stroke-opacity=".4"/>
<path class="signal" d="M32 212H848" stroke="{CYAN}" stroke-width="2"/>
<g class="pulse" color="{VIOLET}" stroke="currentColor" fill="none" opacity=".68" stroke-width="1.5">
  {ornament}
</g>
{detail}
{text(32, 65, "@" + profile["usuario"], 18, CYAN, mono=True, weight=600)}
{text(32, 119, name, 47, weight=700)}
{text(34, 157, title, 25, VIOLET, weight=650)}
{text(34, 189, "  /  ".join(profile["especialidades"]), 16, MUTED)}
"""
    return svg(f"{name} | {title}", height, body)


def project_card(project):
    height = 104
    color = THEME[project["acento"]]
    art = PICTOGRAMS[project["tema"]]
    body = (
        panel(height)
        + f'<path d="M.6 16v72" stroke="{color}" stroke-width="2"/>'
        + f'<g transform="translate(798 30)" stroke="{color}" fill="none" stroke-width="1.5">{art}</g>'
        + text(26, 42, project["nome"], 28, weight=700)
        + text(26, 73, project["chamada"], 19, MUTED)
        + text(765, 58, project["etapa"], 16, color, mono=True, anchor="end")
    )
    return svg(f'{project["nome"]} | {project["chamada"]}', height, body)


def img(source, alt):
    return f'<img src="{escape(source, quote=True)}" width="880" alt="{escape(alt, quote=True)}" />'


def project_section(project):
    card = img(f'{ASSETS}/{project["id"]}.svg', project["chamada"])
    link = project.get("link")
    lines = [f'### {project["nome"]}', "", card, "", project["resumo"], "",
             "**Tecnologias e práticas**  " + ", ".join(project["tecnologias"])]
    if link:
        lines.extend(["", f"[Ver a versão pública]({link})"])
    return lines


def profile_markdown(profile):
    name, title = profile["nome"], profile["cargo"]
    lines = [
        "<!-- Gerado por scripts/gerar_perfil.py a partir de config/perfil.json. -->",
        img(f"{ASSETS}/cabecalho.svg", f"{name}, {title}"),
        "",
        f'[LinkedIn]({profile["linkedin"]}) · [Currículo em PDF](docs/curriculo-hadyel-oliveira.pdf) · '
        "[Projetos autorais](#projetos-autorais) · [Atividade](#atividade-no-github)",
        "",
        "## Sobre mim", "", profile["sobre"], "",
        "## Experiência e competências", "", *[f"- {item}" for item in profile["atuacao"]],
        "",
    ]
    for role in profile["experiencia"]:
        lines.append(f'- **{role["titulo"]}** ({role["periodo"]}). {role["resumo"]}')
    lines += ["", "### Formação", ""]
    lines.extend(f'- **{item["titulo"]}**. {item["detalhe"].replace(" | ", ". ")}.' for item in profile["formacao"])
    lines += ["", "## Projetos autorais", "",
              "O ecossistema DÔBLA reúne um ambiente de coordenação de agentes, um método de projeto e um laboratório de serviços remotos."]
    for project in profile["projetos"]:
        lines += ["", *project_section(project)]
    lines += ["", "## Projetos e experiências profissionais", ""]
    for case in profile["casos"]:
        lines += [f'<details>\n<summary>{escape(case["titulo"])}</summary>', "",
                  f'**Problema.** {case["problema"]}', "",
                  f'**Solução e integrações.** {case["solucao"]}', "",
                  f'**Minha participação.** {case["participacao"]}', "",
                  f'**Evidência de entrega.** {case["evidencia"]}', "",
                  "</details>", ""]
    lines += ["## Tecnologias e ferramentas", ""]
    for group in profile["tecnologias"]:
        tags = " ".join(f"\x60{item}\x60" for item in group["itens"])
        lines.append(f'- **{group["grupo"]}**. {tags}')
    lines += [
        "", "## Atividade no GitHub", "",
        "Atividade dos últimos 365 dias e estatísticas dos repositórios públicos próprios. "
        "O calendário inclui as contagens privadas agregadas quando disponibilizadas pelo GitHub.",
    ]
    for asset, alt in [
        ("resumo", "Contribuições e estatísticas dos repositórios públicos"),
        ("calendario", "Calendário com a intensidade das contribuições por dia"),
        ("calendario-3d", "Calendário isométrico em que a altura mostra a intensidade das contribuições"),
        ("historico", "Histórico de contribuições por mês"),
        ("linguagens", "Linguagens por volume de código nos repositórios públicos próprios"),
    ]:
        lines += ["", img(f"assets/github/{asset}.svg", alt)]
    url = f'https://github.com/{profile["usuario"]}'
    lines += [
        "", f"[Atividade no GitHub]({url}#contribution-activity) · [Repositórios públicos]({url}?tab=repositories)",
        "", "## Contato e currículo", "",
        f'[LinkedIn]({profile["linkedin"]}) · [Currículo em PDF](docs/curriculo-hadyel-oliveira.pdf)',
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica se os arquivos gerados estão atualizados.")
    args = parser.parse_args()
    profile = config("perfil")
    write_text(f"{ASSETS}/cabecalho.svg", banner(profile), args.check)
    for project in profile["projetos"]:
        write_text(f'{ASSETS}/{project["id"]}.svg', project_card(project), args.check)
    write_text("README.md", profile_markdown(profile), args.check)


if __name__ == "__main__":
    main()

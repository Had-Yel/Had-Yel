"""Gera a versão pública de uma página do currículo."""

from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer

from visual import ROOT, config


def main():
    profile = config("perfil")
    output = ROOT / "docs" / "curriculo-hadyel-oliveira.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)
    ink = colors.HexColor("#211637")
    accent = colors.HexColor("#563297")
    gray = colors.HexColor("#48455a")
    styles = {
        "name": ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=28, leading=32, textColor=ink),
        "role": ParagraphStyle("role", fontName="Helvetica-Bold", fontSize=13.5, leading=18, textColor=accent),
        "link": ParagraphStyle("link", fontSize=9.5, leading=15, textColor=accent),
        "head": ParagraphStyle("head", fontName="Helvetica-Bold", fontSize=12.5, leading=15,
                               textColor=accent, spaceBefore=11, spaceAfter=4, keepWithNext=True),
        "base": ParagraphStyle("base", fontName="Helvetica", fontSize=10.25, leading=14,
                               textColor=gray, spaceAfter=5),
    }
    story = []

    def add(value, style="base"):
        story.append(Paragraph(value, styles[style]))

    def labeled(label, value):
        add(f"<b>{escape(label)}</b> {escape(value)}")

    add(escape(profile["nome"]), "name")
    add(escape(profile["cargo"]), "role")
    contact = quoteattr(profile["linkedin"])
    github = quoteattr(f'https://github.com/{profile["usuario"]}')
    add(f'<a href={contact}>LinkedIn</a> &nbsp;&nbsp; / &nbsp;&nbsp; '
        f'<a href={github}>github.com/{escape(profile["usuario"])}</a>', "link")
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=.8, color=colors.HexColor("#d9cceb"), spaceAfter=8))

    add("Perfil profissional", "head")
    add(escape(profile["sobre"]))
    add("Experiência", "head")
    for role in profile["experiencia"]:
        period = role["periodo"].replace("–", "-")
        labeled(role["titulo"], f'({period}). {role["resumo"]}')
    add("Projetos autorais", "head")
    for project in profile["projetos"]:
        labeled(project["nome"] + ".", project["chamada"] + ".")
    add("Competências técnicas", "head")
    for group in profile["tecnologias"]:
        labeled(group["grupo"] + ".", ", ".join(group["itens"]) + ".")
    add("Formação e idiomas", "head")
    for item in profile["formacao"]:
        labeled(item["titulo"] + ".", item["detalhe"].replace(" | ", ". ") + ".")
    add(escape(", ".join(profile["idiomas"])) + ".")

    pdf = SimpleDocTemplate(
        str(output), pagesize=A4, leftMargin=49, rightMargin=49,
        topMargin=46, bottomMargin=42, author=profile["nome"],
        title=f'Currículo | {profile["nome"]}', invariant=1,
    )
    pdf.build(story)


if __name__ == "__main__":
    main()

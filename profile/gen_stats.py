"""Gera os cards do modelo com dados públicos e contribuições agregadas de Had-Yel."""
import json
import os
import sys
import urllib.request
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote

from github_public import API, contributions, fetch, public_repos, weeks

from theme import BORDER, CYAN, GREEN, MONO, MUTED, PANEL, SANS, TEXT, VIOLET, svg, text

OUT = Path(__file__).parent
USER = os.environ.get("GH_USER", "Had-Yel")
PROFESSIONAL_START = date(2026, 1, 1)
HEAT_LEVELS = ["#1b1f2e", "#3b2a6b", "#5b3fb0", "#8b6cf0", "#c4b5fd"]

LANG_COLORS = {"JavaScript/TypeScript": "#f1e05a", "Python": "#3572A5", "C": "#a8b9cc",
               "C++": "#f34b7d", "COBOL": "#22d3ee", "Java": "#b07219", "SQL": "#e38c00",
               "HTML": "#e34c26", "CSS": "#a78bfa", "PowerShell": "#5391fe", "Bash": "#4ade80",
               "Google Apps Script": "#34a853"}


# ------------------------------------------------------------------ coleta
def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    return res["data"]


Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){ createdAt
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalPullRequestContributions
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    } } }"""

def visible_commits(token, start_date, today, days):
    if not token:
        return None
    commits = 0
    try:
        for year in range(start_date.year, today.year + 1):
            start = max(start_date, date(year, 1, 1))
            end = min(today, date(year, 12, 31))
            result = gql(Q_YEAR, {"login": USER, "from": f"{start}T00:00:00Z",
                                  "to": f"{end}T23:59:59Z"}, token)["user"]["contributionsCollection"]
            comparison = {date.fromisoformat(d["date"]): d["contributionCount"]
                          for week in result["contributionCalendar"]["weeks"]
                          for d in week["contributionDays"] if start.isoformat() <= d["date"] <= end.isoformat()}
            expected = {day: count for day, count in days.items() if start <= day <= end}
            if comparison != expected:
                return None
            commits += result["totalCommitContributions"]
    except (HTTPError, URLError, RuntimeError, KeyError, TypeError, TimeoutError):
        # O token embutido pode não ter cobertura para esse campo.
        return None
    return commits


def collect(token):
    today = datetime.now(timezone.utc).date()
    public_user = json.loads(fetch(f"{API}/users/{quote(USER, safe='')}", token))
    created = date.fromisoformat(public_user["created_at"][:10])
    start = max(PROFESSIONAL_START, created)
    window_start = max(start, today - timedelta(days=364))
    all_days = contributions(USER, start, today)
    recent = {day: count for day, count in all_days.items() if day >= window_start}
    repos = sum(not repo["fork"] for repo in public_repos(USER, token))
    return {
        "total": sum(all_days.values()), "since": PROFESSIONAL_START.year,
        "commits": visible_commits(token, start, today, all_days),
        "active": sum(bool(count) for count in recent.values()), "repos": repos,
        "last_year": sum(recent.values()), "calendar": weeks(recent),
    }


# ------------------------------------------------------------------ desenho
def fmt(n):
    return f"{n:,}".replace(",", ".")


def stats_card(d):
    W, H = 880, 170
    tiles = [
        (fmt(d["total"]), "CONTRIBUIÇÕES", f"desde {d['since']}", VIOLET),
        (fmt(d["commits"]), "COMMITS", "visíveis à API", CYAN) if d["commits"] is not None
        else (fmt(d["active"]), "DIAS ATIVOS", "no último ano", CYAN),
        (fmt(d["last_year"]), "NO ÚLTIMO ANO", "contribuições", GREEN),
        (fmt(d["repos"]), "REPOSITÓRIOS", "públicos próprios", "#f472b6"),
    ]
    tw, gap = 205, 20
    out = []
    for i, (num, lab, sub, c) in enumerate(tiles):
        x = i * (tw + gap)
        dl = 0.15 + i * 0.15
        out.append(f"""<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{dl:.2f}s" fill="freeze"/>
<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur=".5s" begin="{dl:.2f}s" fill="freeze"/>
<rect x="{x+.5}" y=".5" width="{tw-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect x="{x+20}" y="22" width="26" height="4" rx="2" fill="{c}"/>
{text(x+20, 92, num, 46, TEXT, SANS, 800, "start", 'letter-spacing="-1"')}
{text(x+20, 124, lab, 11.5, c, MONO, 700, "start", 'letter-spacing="2"')}
{text(x+20, 145, sub, 12.5, MUTED, MONO)}
</g>""")
    return svg(W, H, "\n".join(out), "Estatísticas: " + ", ".join(f"{t[0]} {t[1].lower()}" for t in tiles))


def presence_card(d, compact=False):
    """Renderiza somente o agregado público das associações de projetos."""
    if set(d) != {"versao", "desde", "presenca_projetos"} or d["versao"] != 2:
        raise ValueError("Exporte o agregado de projetos versão 2 antes de gerar o cartão.")
    start = date.fromisoformat(d["desde"])
    presence = d["presenca_projetos"]
    if set(presence) != {"projetos", "linguagens", "tecnologias"}:
        raise ValueError("Agregado de projetos inválido.")
    projects = presence["projetos"]
    if type(projects) is not int or projects < 1:
        raise ValueError("Quantidade de projetos inválida.")
    selection = json.loads(Path(__file__).with_name("tecnologias-exibidas.json").read_text(encoding="utf-8"))
    if (not isinstance(selection, list) or not selection
            or any(not isinstance(name, str) or not name.strip() for name in selection)
            or len(selection) != len(set(selection))):
        raise ValueError("Seleção editorial inválida.")
    if not isinstance(presence["tecnologias"], dict) or set(presence["tecnologias"]) != set(selection):
        raise ValueError("O agregado precisa corresponder à seleção editorial de tecnologias.")
    groups = []
    for key in ("linguagens", "tecnologias"):
        items = presence[key]
        if not isinstance(items, dict) or not items or any(
            not name or type(count) is not int or not (1 if key == "linguagens" else 0) <= count <= projects
            for name, count in items.items()
        ):
            raise ValueError(f"Contagens inválidas em {key}.")
        groups.append(sorted(items.items(), key=lambda pair: (-pair[1], pair[0].casefold())))
    languages, technologies = groups

    W, gap, columns = (464, 20, 2) if compact else (880, 24, 3)
    step = (W - 2 * gap) / columns
    heading = 82 if compact else 61
    row_height = 24
    language_rows = (len(languages) + columns - 1) // columns
    tech_rows = (len(technologies) + columns - 1) // columns
    divider = heading + 30 + language_rows * row_height
    H = divider + 49 + tech_rows * row_height

    months = "jan fev mar abr mai jun jul ago set out nov dez".split()
    scope = f"desde {months[start.month - 1]}/{start.year}"
    audience = "projeto profissional ou pessoal" if projects == 1 else "projetos profissionais e pessoais"
    sample = f"{fmt(projects)} {audience} · {scope}"
    out = [
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        text(gap, 34, "LINGUAGENS E TECNOLOGIAS MAIS UTILIZADAS", 11.5, VIOLET, MONO, 700, "start",
             'letter-spacing="1.4"'),
        text(gap if compact else W - gap, 55 if compact else 34,
             sample, 11, MUTED, MONO, 400, "start" if compact else "end"),
        text(gap, heading, "LINGUAGENS", 11, CYAN, MONO, 700, "start", 'letter-spacing="1"'),
        text(W - gap, heading, "presença nos projetos", 11, MUTED, MONO, 400, "end"),
    ]

    label_inset, count_inset = (14, 6) if compact else (18, 18)
    language_size = 13.5 if compact else 14

    def rows(entries, top, is_language):
        for i, (name, count) in enumerate(entries):
            x = gap + (i % columns) * step
            y = top + (i // columns) * row_height
            highlight = not is_language and name == "n8n"
            measure = f"{fmt(count)} proj."
            label = text(x + label_inset if is_language else x, y, name, language_size if is_language else (14 if compact else 13),
                         "#ff7aa4" if highlight else TEXT, SANS, 800 if highlight else 600)
            total = text(x + step - count_inset, y, measure, 11.5, "#ff7aa4" if highlight else MUTED,
                         MONO, 700 if highlight else 400, "end")
            if is_language:
                marker = f'<circle cx="{x+5:.1f}" cy="{y-4}" r="5" fill="{LANG_COLORS.get(name, "#8b949e")}"/>'
                out.append('<g><animate attributeName="opacity" from=".35" to="1" dur=".6s" fill="freeze"/>'
                           + marker + label + total + "</g>")
            else:
                out.append(label + total)

    rows(languages, heading + 29, True)
    out.extend([
        f'<line x1="{gap}" y1="{divider}" x2="{W-gap}" y2="{divider}" stroke="{BORDER}"/>',
        text(gap, divider + 24, "TECNOLOGIAS E AUTOMAÇÕES", 11, CYAN, MONO, 700, "start", 'letter-spacing="1"'),
        text(W - gap, divider + 24, "presença nos projetos", 11, MUTED, MONO, 400, "end"),
    ])
    rows(technologies, divider + 52, False)
    return svg(W, H, "\n".join(out), f"Linguagens e tecnologias · {sample}.")


def documented_activity(calendar):
    """Cruza os dias documentados com as datas do calendário público."""
    data = json.loads((OUT / "atividade-projetos.json").read_text(encoding="utf-8"))
    visible = {day for week in calendar[-53:] for day, _ in week}
    recorded = set()
    minutes = 0
    seen_years = set()
    for entry in data.get("anos", [data]):
        year = entry["ano"]
        if type(year) is not int or not PROFESSIONAL_START.year <= year <= 9999 or year in seen_years:
            raise ValueError("Ano inválido ou duplicado")
        seen_years.add(year)
        seen_months = set()
        for row in entry["meses"]:
            month, days, measured, duration = (row[k] for k in ("mes", "dias", "dias_com_duracao", "minutos"))
            if type(month) is not int or not 1 <= month <= 12 or month in seen_months:
                raise ValueError("Mês inválido ou duplicado")
            seen_months.add(month)
            if any(type(day) is not int or not 1 <= day <= monthrange(year, month)[1] for day in days):
                raise ValueError("Data de atividade inválida")
            dates = {date(year, month, day).isoformat() for day in days}
            if len(dates) != len(days) or type(measured) is not int or not 0 <= measured <= len(dates):
                raise ValueError("Cobertura de dias inválida")
            if duration is None:
                if measured:
                    raise ValueError("Dias com duração exigem minutos documentados")
            elif type(duration) is not int or measured == 0 or not measured <= duration <= measured * 1440:
                raise ValueError("Duração inválida")
            recorded.update(dates & visible)
            # O total é mensal. Só some quando todas as datas do mês estiverem visíveis.
            if duration and dates <= visible:
                minutes += duration
    return recorded, minutes


def activity_legend(x, y, recorded=None, minutes=0):
    external = "Fora do GitHub"
    if recorded is not None:
        external += f" · {len(recorded)} dias"
        if minutes:
            hours, remainder = divmod(minutes, 60)
            duration = f"{hours}h{remainder:02d}" if remainder else f"{hours}h"
            external += f" · {duration} documentadas"
    out = []
    for offset, label, color in [(0, "Dentro do GitHub", HEAT_LEVELS[3]), (130, external, CYAN)]:
        swatch_x = x + offset
        out.append(f'<rect x="{swatch_x}" y="{y-10}" width="11" height="11" rx="3" fill="{color}"/>'
                   + text(swatch_x + 17, y, label, 11, MUTED, MONO))
    return "".join(out)


def activity_title(day, count, external):
    label = f"{count} " + ("contribuição" if count == 1 else "contribuições") + " no GitHub"
    if external:
        label += " · atividade fora do GitHub"
    return f"<title>{dia_br(day)}: {label}</title>"


def heatmap(d, recorded, minutes):
    W, H = 880, 200
    cal = d["calendar"][-53:]
    cell, gap = 12, 3
    x0, y0 = 52, 66
    levels = HEAT_LEVELS
    mx = max([c for w in cal for _, c in w] + [1])

    def lvl(c):
        if c == 0:
            return 0
        r = c / mx
        return 1 if r <= .15 else 2 if r <= .35 else 3 if r <= .65 else 4

    out = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           text(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO", 11.5, VIOLET, MONO, 700, "start", 'letter-spacing="2"'),
           f'<text x="{W-24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5">'
           f'<tspan fill="{TEXT}" font-weight="700">{fmt(d["last_year"])}</tspan><tspan fill="{MUTED}"> contribuições</tspan></text>']
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    last_m = None
    for wi, week in enumerate(cal):
        x = x0 + wi * (cell + gap)
        m = int(week[0][0][5:7])
        if m != last_m and wi < len(cal) - 2:
            out.append(text(x, y0 - 10, meses[m - 1], 11, MUTED, MONO))
            last_m = m
        dl = 0.1 + wi * 0.025
        cells = []
        for day, cnt in week:
            wd = (date.fromisoformat(day).weekday() + 1) % 7  # domingo = 0
            y = y0 + wd * (cell + gap)
            external = day in recorded
            color = CYAN if external and not cnt else levels[lvl(cnt)]
            shape = f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{color}"/>'
            if external and cnt:
                shape += f'<rect x="{x+7}" y="{y+1}" width="4" height="10" rx="1.5" fill="{CYAN}"/>'
            cells.append(f'<g>{activity_title(day, cnt, external)}{shape}</g>')
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{dl:.3f}s" fill="freeze"/>{"".join(cells)}</g>')
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        out.append(text(x0 - 10, y0 + i * (cell + gap) + 10, lab, 10.5, MUTED, MONO, 400, "end"))
    out.append(activity_legend(24, H - 14, recorded, minutes))
    lx = W - 24 - 5 * 15 - 40
    out.append(text(lx - 8, H - 14, "menos", 10.5, MUTED, MONO, 400, "end"))
    for i, c in enumerate(levels):
        out.append(f'<rect x="{lx + i*15}" y="{H-24}" width="11" height="11" rx="3" fill="{c}"/>')
    out.append(text(lx + 5 * 15 + 4, H - 14, "mais", 10.5, MUTED, MONO))
    return svg(W, H, "\n".join(out),
               f"{d['last_year']} contribuições no GitHub e {len(recorded)} dias de atividade fora do GitHub no último ano")


def dia_br(iso):
    """2026-10-26 -> 26/10/2026"""
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def _shade(hex_color, f):
    """Escurece uma cor (#rrggbb) multiplicando os canais por f."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def heatmap_3d(d, recorded):
    """Mesmo calendário do heatmap, com um terceiro eixo: a altura de cada dia
    é proporcional à raiz das contribuições (a raiz evita que um dia atípico
    achate todo o resto)."""
    W, H = 880, 350
    cal = d["calendar"][-53:]
    days = [(day, cnt) for w in cal for day, cnt in w]
    mx = max([c for _, c in days] + [1])

    # projeção axonométrica: semanas andam para a direita, dias da semana para a frente
    WX, WY = 13.6, 2.2      # vetor de 1 semana na tela
    DX, DY = -8.0, 7.0      # vetor de 1 dia na tela
    ZMAX = 92               # altura do dia mais ativo
    S = 0.78                # tamanho do bloco dentro da célula (o resto é o vão)
    ox, oy = 92, 150

    def P(w, dd, z=0.0):
        return ox + w * WX + dd * DX, oy + w * WY + dd * DY - z

    def pts(*ps):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

    levels = HEAT_LEVELS

    def lvl(c):
        if c == 0:
            return 0
        r = (c / mx) ** 0.5
        return 1 if r <= .2 else 2 if r <= .4 else 3 if r <= .65 else 4

    def faces(w, dd, h):
        a, b = w, dd
        top = pts(P(a, b, h), P(a + S, b, h), P(a + S, b + S, h), P(a, b + S, h))
        front = pts(P(a, b + S, 0), P(a + S, b + S, 0), P(a + S, b + S, h), P(a, b + S, h))
        side = pts(P(a + S, b, 0), P(a + S, b + S, 0), P(a + S, b + S, h), P(a + S, b, h))
        return top, front, side

    def stripe(a, b, z):
        return pts(P(a + .55*S, b, z), P(a + S, b, z),
                   P(a + S, b + S, z), P(a + .55*S, b + S, z))

    out = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
           text(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO · 3D", 11.5, VIOLET, MONO, 700, "start", 'letter-spacing="2"'),
           f'<text x="{W-24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5">'
           f'<tspan fill="{TEXT}" font-weight="700">{fmt(d["last_year"])}</tspan><tspan fill="{MUTED}"> contribuições</tspan></text>']

    # chão: sombra suave sob a grade
    n = len(cal)
    out.append(f'<polygon points="{pts(P(-.3, -.3), P(n + .1, -.3), P(n + .1, 7.1), P(-.3, 7.1))}" '
               f'fill="#0d0f16" stroke="{BORDER}" stroke-width="1"/>')

    # ordem do pintor: de trás (w+d pequeno) para a frente
    cells = []
    for wi, week in enumerate(cal):
        for day, cnt in week:
            wd = (date.fromisoformat(day).weekday() + 1) % 7  # domingo = 0
            cells.append((wi + wd, wi, wd, day, cnt))
    cells.sort()

    for _, wi, wd, day, cnt in cells:
        external = day in recorded
        c = CYAN if external and not cnt else levels[lvl(cnt)]
        h = 2.0 if cnt == 0 else 4 + ZMAX * (cnt / mx) ** 0.5
        top, front, side = faces(wi, wd, h)
        polys = [(top, c), (front, _shade(c, .62)), (side, _shade(c, .42))]
        if cnt == 0:
            out.append("<g>" + "".join(f'<polygon points="{p}" fill="{f}"/>' for p, f in polys)
                       + activity_title(day, cnt, external) + "</g>")
            continue
        flat = faces(wi, wd, 2.0)
        if external:
            # A faixa ciano acompanha a face superior durante a animação.
            polys.append((stripe(wi, wd, h), CYAN))
            flat += (stripe(wi, wd, 2.0),)
        dl = 0.25 + wi * 0.03
        anim = []
        for (p, f), p0 in zip(polys, flat):
            anim.append(f'<polygon points="{p}" fill="{f}"><animate attributeName="points" from="{p0}" to="{p}" '
                        f'dur=".6s" begin="{dl:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .3 1" keyTimes="0;1"/></polygon>')
        out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{dl:.2f}s" fill="freeze"/>'
                   + activity_title(day, cnt, external) + "".join(anim) + "</g>")

    # meses na borda da frente e dias da semana na lateral
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    last_m = None
    for wi, week in enumerate(cal):
        m = int(week[0][0][5:7])
        if m != last_m and wi < n - 2:
            x, y = P(wi, 7.9)
            out.append(text(round(x, 1), round(y + 4, 1), meses[m - 1], 11, MUTED, MONO))
            last_m = m
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        x, y = P(-.7, i + .5)
        out.append(text(round(x, 1), round(y + 4, 1), lab, 10.5, MUTED, MONO, 400, "end"))

    # resumo no canto vazio (alto à direita)
    active = sum(1 for _, c in days if c)
    best = cur = 0
    for _, c in days:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    info = [(f"{active}", "dias ativos", CYAN), (f"{best} dias", "maior sequência", GREEN),
            (f"{d['last_year'] / max(active, 1):.1f}".replace(".", ","), "média por dia ativo", VIOLET)]
    for i, (num, lab, col) in enumerate(info):
        x = 24 + i * 140
        out.append(f'<rect x="{x}" y="58" width="18" height="3" rx="1.5" fill="{col}"/>'
                   + text(x, 86, num, 20, TEXT, SANS, 800)
                   + text(x, 103, lab, 10.5, MUTED, MONO))

    # legenda: origem da atividade e escala de contribuições
    out.append(activity_legend(W - 256, 61))
    lx = W - 24 - 5 * 15 - 30
    out.append(text(lx - 8, 86, "menos", 10.5, MUTED, MONO, 400, "end"))
    for i, c in enumerate(levels):
        hh = 3 + i * 3
        out.append(f'<rect x="{lx + i*15}" y="{87-hh}" width="11" height="{hh}" rx="1.5" fill="{c}"/>')
    out.append(text(lx + 5 * 15 + 4, 86, "mais", 10.5, MUTED, MONO))
    out.append(text(W - 24, 103, "altura = contribuições no GitHub", 10.5, MUTED, MONO, 400, "end"))
    return svg(W, H, "\n".join(out),
               f"{d['last_year']} contribuições no GitHub e {len(recorded)} dias de atividade fora do GitHub no último ano, em 3D")


def render(d):
    recorded, minutes = documented_activity(d["calendar"])
    projects = json.loads((OUT / "estatisticas-projetos.json").read_text(encoding="utf-8"))
    (OUT / "stats.svg").write_text(stats_card(d), encoding="utf-8")
    (OUT / "langs.svg").write_text(presence_card(projects), encoding="utf-8", newline="\n")
    (OUT / "langs-mobile.svg").write_text(presence_card(projects, compact=True), encoding="utf-8", newline="\n")
    (OUT / "heatmap.svg").write_text(heatmap(d, recorded, minutes), encoding="utf-8")
    (OUT / "heatmap-3d.svg").write_text(heatmap_3d(d, recorded), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--mock":
        data = json.loads(Path(sys.argv[2]).read_text())
    else:
        data = collect(os.environ.get("GH_TOKEN"))
    render(data)
    print("ok")
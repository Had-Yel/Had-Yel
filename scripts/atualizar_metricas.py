"""Atualiza os gráficos do perfil com dados reais do GitHub."""

import argparse
import math
from collections import Counter
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError

from github_dados import collect
from visual import THEME, config, panel, svg, text, write_text

ASSETS = "assets/github"
CYAN, MUTED, VIOLET, HEAT = (THEME[key] for key in ("ciano", "suave", "violeta", "calor"))
MONTH = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


CHART_MOTION = """
.rise {animation:rise .66s ease-out both;}
.day {animation:appear .53s ease-out both;}
.prism {transform-box:fill-box;transform-origin:center bottom;animation:grow 1.12s cubic-bezier(.16,.75,.28,1) both;}
.bar {transform-box:fill-box;transform-origin:left center;animation:extend .78s cubic-bezier(.16,.75,.28,1) both;}
@keyframes rise {from{opacity:.22;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
@keyframes appear {from{opacity:.23}to{opacity:1}}
@keyframes grow {from{transform:scaleY(.12)}to{transform:scaleY(1)}}
@keyframes extend {from{transform:scaleX(.1)}to{transform:scaleX(1)}}
"""


def number(value):
    return f"{value:,}".replace(",", ".")


def summary(days, restricted, lifetime, stats, compact=False):
    width, height = (458, 344) if compact else (880, 188)
    entries = [
        ("Desde a criação", lifetime),
        ("Últimos 365 dias", sum(days.values())),
        ("Repositórios públicos", stats["repos"]),
        ("Estrelas recebidas", stats["stars"]),
        ("Forks recebidos", stats["forks"]),
    ]
    body = (
        panel(height, width)
        + text(24, 36, "Atividade e repositórios", 24, weight=750)
        + f'<circle cx="{width-28}" cy="28" r="5" fill="{CYAN}">'
          f'<animate attributeName="fill" values="{CYAN};{THEME["menta"]};{THEME["dourado"]};{CYAN}" '
          'dur="8s" repeatCount="indefinite"/></circle>'
    )
    for index, (label, value) in enumerate(entries):
        if compact:
            x = 24 + 221*(index % 2)
            y = 83 + 71*(index // 2)
        else:
            x, y = 24 + 168*index, 94
        accent = CYAN if index < 2 else VIOLET
        body += (
            f'<g class="rise" style="animation-delay:{index * .09:.2f}s">'
            + text(x, y, number(value), 34, accent, weight=750, mono=True)
            + text(x, y+25, label, 15, MUTED)
            + '</g>'
        )
    start, end = next(iter(days)), next(reversed(days))
    span = f'{start:%d/%m/%Y} a {end:%d/%m/%Y}'
    baseline = height - 54
    body += f'<path d="M24 {baseline-12}H{width-24}" stroke="{THEME["borda"]}"/>'
    body += text(24, baseline+7, f"365 dias: {span}", 14, MUTED)
    if restricted:
        body += text(24, baseline+28, f"Contribuições privadas agregadas: {number(restricted)}", 14, MUTED)
    return svg("Atividade e repositórios", height, body, width, CHART_MOTION)


def grid(days):
    start = next(iter(days))
    offset = (start.weekday() + 1) % 7
    for day, count in days.items():
        index = (day - start).days + offset
        yield day, count, index // 7, index % 7


def color_level(count, peak):
    if not count:
        return 0
    return min(4, math.ceil(4 * math.log1p(count) / math.log1p(peak)))


def day_label(day, count):
    return f"{day:%d/%m/%Y}: {number(count)} contribuições"


def calendar(days):
    height = 229
    peak = max(days.values())
    body = panel(height) + text(26, 35, "Calendário de contribuições", 23, weight=700)
    for row, name in [(1, "seg"), (3, "qua"), (5, "sex")]:
        body += text(26, 82 + row * 15, name, 12, MUTED, mono=True)
    last_label = -5
    for day, count, week, row in grid(days):
        x, y = 60 + week * 15, 72 + row * 15
        if day.day == 1 and week - last_label >= 4:
            body += text(x, 62, MONTH[day.month - 1], 12, MUTED, mono=True)
            last_label = week
        color = HEAT[color_level(count, peak)]
        body += f'<rect class="day" style="animation-delay:{week * .017:.3f}s" x="{x}" y="{y}" width="12" height="12" rx="2" fill="{color}"><title>{day_label(day, count)}</title></rect>'
    body += text(26, 202, "Intensidade diária", 14, MUTED)
    body += text(686, 202, "Menos", 13, MUTED)
    for index, color in enumerate(HEAT):
        body += f'<rect x="{730 + 14 * index}" y="191" width="11" height="11" rx="2" fill="{color}"/>'
    body += text(807, 202, "Mais", 13, MUTED)
    return svg("Calendário dos últimos 365 dias", height, body, css=CHART_MOTION)


def darken(color, factor):
    return "#" + "".join(f"{int(int(color[i:i+2], 16) * factor):02x}" for i in (1, 3, 5))


def isometric_calendar(days):
    height = 251
    peak = max(days.values())
    body = panel(height) + text(26, 35, "Contribuições em 3D", 23, weight=700)
    body += text(26, 62, "Altura proporcional à intensidade em escala logarítmica.", 15, MUTED)
    cells = sorted(grid(days), key=lambda cell: 1.16 * cell[2] + 6.0 * cell[3])
    for day, count, week, row in cells:
        x = 92 + 14.2 * week - 7.2 * row
        y = 119 + 1.16 * week + 6.0 * row
        z = 34 * math.log1p(count) / math.log1p(peak) if count else 0
        y_top = y - z
        top = [(x, y_top), (x+13, y_top+1.1), (x+7.0, y_top+6.1), (x-6, y_top+5)]
        points = " ".join(f"{a:.1f},{b:.1f}" for a, b in top)
        color = HEAT[color_level(count, peak)]
        if count:
            body += f'<g class="prism" style="animation-delay:{week * .018 + row * .035:.3f}s">'
            for left, right, shade in [(1, 2, .55), (2, 3, .74)]:
                a, b = top[left]
                c, d = top[right]
                face = f"{a:.1f},{b:.1f} {c:.1f},{d:.1f} {c:.1f},{d+z:.1f} {a:.1f},{b+z:.1f}"
                body += f'<polygon points="{face}" fill="{darken(color, shade)}"/>'
        body += f'<polygon points="{points}" fill="{color}"><title>{day_label(day, count)}</title></polygon>'
        if count:
            body += "</g>"
    return svg("Vista isométrica dos últimos 365 dias", height, body, css=CHART_MOTION)


def history(days):
    height = 233
    monthly = Counter()
    for day, count in days.items():
        monthly[day.year, day.month] += count
    peak = max(monthly.values()) or 1
    body = panel(height) + text(26, 35, "Contribuições por mês", 23, weight=700)
    body += text(26, 62, "Meses nas extremidades podem estar incompletos.", 15, MUTED)
    body += f'<path d="M26 189H854" stroke="{THEME["borda"]}"/>'
    step = 828 / len(monthly)
    for index, ((year, month), count) in enumerate(monthly.items()):
        x = 26 + step * index + step / 2
        bar = 91 * count / peak
        label = f"{MONTH[month-1]}/{year % 100:02d}"
        if bar:
            accent = CYAN if index == len(monthly) - 1 else VIOLET
            body += f'<rect class="prism" style="animation-delay:{index * .055:.3f}s" x="{x - 17:.1f}" y="{189 - bar:.1f}" width="34" height="{bar:.1f}" rx="3" fill="{accent}"/>'
        body += text(round(x), round(181 - bar), number(count), 13, MUTED, mono=True, anchor="middle")
        body += text(round(x), 211, label, 12, MUTED, mono=True, anchor="middle")
    return svg("Contribuições por mês", height, body, css=CHART_MOTION)


def languages(stats):
    counts = stats["languages"]
    total = counts.total()
    entries = counts.most_common(7)
    if len(counts) > 7:
        entries.append(("Outras", total - sum(value for _, value in entries)))
    height = 107 + len(entries) * 29
    body = panel(height) + text(26, 35, "Linguagens nos repositórios públicos", 23, weight=700)
    body += text(26, 62, "Distribuição por bytes de código segundo o GitHub.", 15, MUTED)
    if not total:
        body += text(26, 87, "Sem linguagens registradas para os repositórios incluídos.", 15, MUTED)
    else:
        for index, (language, count) in enumerate(entries):
            y = 88 + index * 29
            proportion = count / total
            percent = f"{proportion:.1%}".replace(".", ",")
            body += text(26, y + 11, language, 15, weight=600)
            body += f'<rect x="210" y="{y}" width="550" height="13" rx="4" fill="{HEAT[0]}"/>'
            body += f'<rect class="bar" style="animation-delay:{index * .075:.3f}s" x="210" y="{y}" width="{550 * proportion:.2f}" height="13" rx="4" fill="{VIOLET}"/>'
            body += text(854, y + 11, percent, 14, MUTED, mono=True, anchor="end")
    return svg("Distribuição de linguagens", height, body, css=CHART_MOTION)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    user = config("perfil")["usuario"]
    today = datetime.now(timezone.utc).date()
    try:
        days, restricted, lifetime, stats = collect(user, today)
    except HTTPError as error:
        raise SystemExit(f"Falha ao consultar o GitHub (HTTP {error.code}).") from None
    except (URLError, TimeoutError, KeyError, ValueError) as error:
        raise SystemExit(f"Coleta abortada: {type(error).__name__}. Confira as fontes no manual.") from None
    assets = {
        "resumo": summary(days, restricted, lifetime, stats),
        "resumo-mobile": summary(days, restricted, lifetime, stats, compact=True),
        "calendario": calendar(days),
        "calendario-3d": isometric_calendar(days),
        "historico": history(days),
        "linguagens": languages(stats),
    }
    for name, content in assets.items():
        write_text(f"{ASSETS}/{name}.svg", content)
    print(f"{len(days)} dias verificados. Gráficos atualizados.")


if __name__ == "__main__":
    main()

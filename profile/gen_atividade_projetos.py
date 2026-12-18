"""Renderiza a atividade de projetos documentada fora do GitHub."""

import calendar
import json
from pathlib import Path

from theme import BORDER, CYAN, GREEN, MONO, MUTED, PANEL, SANS, TEXT, VIOLET, svg, text

OUT = Path(__file__).parent
MONTHS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def duration(minutes):
    if minutes is None:
        return "—"
    hours, remainder = divmod(minutes, 60)
    return f"{hours}h{remainder:02d}" if remainder else f"{hours}h"


def validate(data):
    year, start = data["ano"], data["inicio"]
    if type(year) is not int or not 2000 <= year <= 9999 or type(start) is not int or not 1 <= start <= 12:
        raise ValueError("Período inválido")
    months = {}
    for row in data["meses"]:
        month, days, measured, minutes = (row[k] for k in ("mes", "dias", "dias_com_duracao", "minutos"))
        if type(month) is not int or not start <= month <= 12 or month in months:
            raise ValueError("Mês inválido ou duplicado")
        if type(days) is not int or type(measured) is not int or not 0 <= measured <= days <= calendar.monthrange(year, month)[1]:
            raise ValueError("Cobertura de dias inválida")
        if minutes is None:
            if measured:
                raise ValueError("Dias com duração exigem minutos documentados")
        elif type(minutes) is not int or measured == 0 or not measured <= minutes <= measured * 1440:
            raise ValueError("Duração inválida")
        months[month] = days, measured, minutes
    if not months:
        raise ValueError("Inclua pelo menos um mês com registro")
    return year, start, months


def chart(data):
    year, start, months = validate(data)
    width, height = 880, 290
    step = 832 / (13 - start)
    days_total = sum(month[0] for month in months.values())
    measured_total = sum(month[1] for month in months.values())
    minutes_total = sum(month[2] or 0 for month in months.values()) if measured_total else None
    peak = max(1, *(month[2] or 0 for month in months.values()))
    out = [
        f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        text(24, 34, "ATIVIDADE DE PROJETOS · FORA DO GITHUB", 12, VIOLET, MONO, 700, extra='letter-spacing="1.5"'),
        text(856, 34, f"{MONTHS[start-1]} a {MONTHS[max(months)-1]} · {year}", 12.5, MUTED, MONO, anchor="end"),
        text(24, 79, str(days_total), 31, TEXT, SANS, 800),
        text(24, 102, "dias com registro", 13, CYAN, MONO),
        text(258, 79, duration(minutes_total), 31, TEXT, SANS, 800),
        text(258, 102, "tempo documentado", 13, GREEN, MONO),
        text(540, 79, f"{measured_total} de {days_total}", 31, TEXT, SANS, 800),
        text(540, 102, "dias com duração verificável", 13, VIOLET, MONO),
        f'<line x1="24" y1="183" x2="856" y2="183" stroke="{BORDER}"/>',
    ]
    for index, month in enumerate(range(start, 13)):
        x = 24 + (index + .5) * step
        days, _, minutes = months.get(month, (None, 0, None))
        h = 48 * (minutes or 0) / peak
        if h:
            out.append(f'<rect x="{x-12:.1f}" y="{183-h:.1f}" width="24" height="{h:.1f}" rx="3" fill="{VIOLET}"/>')
        out.extend([
            text(x, 202, MONTHS[month-1], 12, TEXT, MONO, 700, "middle"),
            text(x, 222, f"{days}d" if days is not None else "—", 12, CYAN if days is not None else MUTED, MONO, anchor="middle"),
            text(x, 243, duration(minutes), 12, GREEN if minutes is not None else MUTED, MONO, anchor="middle"),
        ])
    out.append(text(24, 272, "Dias registrados e tempo documentado por mês · — indica ausência de dados", 12, MUTED, MONO))
    return svg(width, height, "\n".join(out), f"Atividade de projetos em {year}: {days_total} dias com registro, {duration(minutes_total)} de tempo documentado")


if __name__ == "__main__":
    data = json.loads((OUT / "atividade-projetos.json").read_text(encoding="utf-8"))
    (OUT / "atividade-projetos.svg").write_text(chart(data), encoding="utf-8", newline="\n")

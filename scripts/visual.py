"""Elementos comuns dos SVGs e acesso à configuração do perfil."""

import json
from html import escape
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 880
SANS = "Inter, Segoe UI, Arial, sans-serif"
MONO = "Consolas, Menlo, monospace"


def config(name):
    return json.loads((ROOT / "config" / (name + ".json")).read_text(encoding="utf-8"))


THEME = config("tema")


def svg(title, height, body, width=WIDTH, css=""):
    label = escape(title)
    style = ""
    if css:
        style = (
            f"<style>{css}\n"
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
            "</style>\n"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:lang="pt-BR" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-labelledby="title">\n<title id="title">{label}</title>\n'
        f"{style}{body}\n</svg>\n"
    )


def text(x, y, value, size=16, color=None, *, mono=False, weight=400, anchor="start", tracking=None):
    color = color or THEME["texto"]
    spacing = f' letter-spacing="{tracking}"' if tracking is not None else ""
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{MONO if mono else SANS}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{spacing}>'
        f'{escape(str(value))}</text>'
    )


def lines(x, y, value, *, columns, step=22, **options):
    return "".join(text(x, y + step * row, label, **options) for row, label in enumerate(
        wrap(value, columns, break_long_words=False, break_on_hyphens=False)
    ))


def panel(height, width=WIDTH, fill=None):
    return (
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="15" '
        f'fill="{fill or THEME["painel"]}" stroke="{THEME["borda"]}"/>'
    )


def write_text(relative, content, check=False):
    path = ROOT / relative
    if check:
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            raise SystemExit(f"Arquivo desatualizado: {relative}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")

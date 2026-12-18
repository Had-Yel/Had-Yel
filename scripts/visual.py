"""Componentes SVG e arquivos comuns do perfil."""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 880


def config(name):
    path = ROOT / "config" / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8"))


THEME = config("tema")


def svg(title, height, body, width=WIDTH):
    label = escape(title)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:lang="pt-BR" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-labelledby="title">\n<title id="title">{label}</title>\n'
        f'{body}\n</svg>\n'
    )


def text(x, y, value, size=16, color=None, *, mono=False, weight=400, anchor="start"):
    family = "Consolas, Menlo, monospace" if mono else "Segoe UI, Arial, sans-serif"
    color = color or THEME["texto"]
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">'
        f'{escape(str(value))}</text>'
    )


def panel(height, width=WIDTH):
    return (
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="16" '
        f'fill="{THEME["painel"]}" stroke="{THEME["borda"]}"/>'
    )


def write_text(relative, content, check=False):
    path = ROOT / relative
    if check:
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            raise SystemExit(f"Arquivo desatualizado: {relative}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")

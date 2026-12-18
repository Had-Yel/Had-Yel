"""Verifica as referências e as versões responsivas do README gerado."""

import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from gerar_perfil import build
from visual import ROOT, config


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.anchors = set()
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.hrefs.append(attrs["href"])
        if tag == "a" and attrs.get("name"):
            self.anchors.add(attrs["name"])
        if tag == "img":
            self.images.append(attrs["src"])
        if tag == "source":
            self.images.append(attrs["srcset"])


class ProfileTests(unittest.TestCase):
    def test_botoes_e_imagens_apontam_para_destinos_reais(self):
        files = build(config("perfil"))
        refs = References()
        refs.feed(files["README.md"])
        for href in refs.hrefs:
            parsed = urlsplit(href)
            if href.startswith("#"):
                self.assertIn(parsed.fragment, refs.anchors)
            elif not parsed.netloc:
                self.assertTrue((ROOT / parsed.path).is_file(), href)
        for image in refs.images:
            self.assertTrue(image in files or (ROOT / image).is_file(), image)
        self.assertIn("docs/curriculo-hadyel-oliveira.pdf", refs.hrefs)
        self.assertIn("https://github.com/Had-Yel/dobla-forge-v0", refs.hrefs)

    def test_variantes_moveis_e_svg_valido(self):
        files = build(config("perfil"))
        self.assertIn("assets/perfil/cabecalho-animado-mobile.svg", files)
        self.assertIn("assets/perfil/dobla-dev-mobile.svg", files)
        self.assertIn("assets/github/resumo-mobile.svg", files["README.md"])
        for name, content in files.items():
            if name.endswith(".svg"):
                self.assertEqual(ElementTree.fromstring(content).tag, "{http://www.w3.org/2000/svg}svg")

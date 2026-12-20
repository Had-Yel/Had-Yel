"""Verificações do agregado sanitizado e do cartão de presença."""
import copy
import json
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

PROFILE = Path(__file__).resolve().parents[1] / "profile"
sys.path.insert(0, str(PROFILE))

from gen_stats import presence_card  # noqa: E402

SVG = {"s": "http://www.w3.org/2000/svg"}


class PresenceCardTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((PROFILE / "estatisticas-projetos.json").read_text(encoding="utf-8"))

    def test_desktop_and_mobile_have_the_same_ranking(self):
        dataset = self.data["presenca_projetos"]
        selection = json.loads((PROFILE / "tecnologias-exibidas.json").read_text(encoding="utf-8"))
        self.assertCountEqual(dataset["tecnologias"].keys(), selection)
        expected = []
        for name in ("linguagens", "tecnologias"):
            expected.extend(sorted(dataset[name].items(), key=lambda item: (-item[1], item[0].casefold())))
        for compact in (False, True):
            with self.subTest(compact=compact):
                raw = presence_card(self.data, compact=compact)
                self.assertEqual(raw, presence_card(self.data, compact=compact))
                root = ET.fromstring(raw)
                labels = [item.text for item in root.findall(".//s:text", SVG)]
                rendered = [(label, labels[i + 1]) for i, label in enumerate(labels)
                            if i + 1 < len(labels) and labels[i + 1].endswith(" proj.")]
                self.assertEqual(rendered, [(name, f"{count} proj.") for name, count in expected])
                self.assertEqual(labels.count("n8n"), 1)

    def test_rejects_aggregate_outside_the_editorial_selection(self):
        for add in (True, False):
            with self.subTest(add=add):
                data = copy.deepcopy(self.data)
                technologies = data["presenca_projetos"]["tecnologias"]
                if add:
                    technologies["Tecnologia fora da seleção"] = 1
                else:
                    technologies.pop(next(iter(technologies)))
                with self.assertRaisesRegex(ValueError, "seleção editorial"):
                    presence_card(data)

    def test_rejects_private_or_legacy_fields(self):
        data = copy.deepcopy(self.data)
        data["inventario"] = []
        with self.assertRaises(ValueError):
            presence_card(data)

    def test_rejects_counts_above_the_number_of_projects(self):
        data = copy.deepcopy(self.data)
        presence = data["presenca_projetos"]
        presence["tecnologias"]["n8n"] = presence["projetos"] + 1
        with self.assertRaises(ValueError):
            presence_card(data)


if __name__ == "__main__":
    unittest.main()

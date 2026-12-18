"""Verifica cobertura e confidencialidade do caminho público de métricas."""

import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from atualizar_metricas import calendar, isometric_calendar
from github_dados import PublicCalendar, collect_calendar, historical_total, validate_calendar


class ContributionTests(unittest.TestCase):
    def test_calendario_publico_le_zero_e_valores_com_separador(self):
        html = """
        <td id="um" data-date="2026-01-01"></td>
        <tool-tip for="um">No contributions on January 1st.</tool-tip>
        <td id="dois" data-date="2026-01-02"></td>
        <tool-tip for="dois">1,023 contributions on January 2nd.</tool-tip>
        """
        parser = PublicCalendar()
        parser.feed(html)
        self.assertEqual(parser.calendar(), {date(2026, 1, 1): 0, date(2026, 1, 2): 1023})

    def test_falha_ao_receber_janela_incompleta(self):
        start = date(2026, 1, 1)
        with self.assertRaises(ValueError):
            validate_calendar({start: 0}, start, date(2026, 1, 2))

    def test_token_do_repositorio_nao_substitui_dados_publicos_divergentes(self):
        day = date(2026, 1, 1)
        with patch.dict("os.environ", {"GITHUB_TOKEN": "token-de-teste"}, clear=True):
            with patch("github_dados.public_calendar", return_value={day: 11}):
                with patch("github_dados.graphql_calendar", return_value=({day: 12}, 3)):
                    self.assertEqual(collect_calendar("Had-Yel", day, day), ({day: 11}, None))

    def test_historico_nao_conta_a_janela_recente_duas_vezes(self):
        first = date(2025, 12, 31)
        recent = {date(2026, 1, 2): 3}
        source_data = [({date(2026, 1, 1): 2}, None), ({first: 1}, None)]
        with patch("github_dados.collect_calendar", side_effect=source_data) as source:
            self.assertEqual(historical_total("Had-Yel", first, recent), 6)
            self.assertEqual(source.call_args_list[0].args[2], date(2026, 1, 1))
            self.assertEqual(source.call_args_list[1].args[1:], (first, first))

    def test_calendarios_sem_atividade_geram_svg_valido(self):
        days = {date(2026, 1, 1): 0}
        for chart in (calendar, isometric_calendar):
            root = ElementTree.fromstring(chart(days))
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

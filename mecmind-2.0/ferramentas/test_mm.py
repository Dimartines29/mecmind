import copy
import json
import re
import unittest
from pathlib import Path

import mm

P = {'sobremetal_diametro_mm': 10, 'sobremetal_comprimento_mm': 10, 'sobremetal_espessura_mm': 10,
     'alerta_relacao_bruto_acabado': 6}
DOC = Path(mm.RAIZ, '.claude/skills/ler-desenho/references/formato-analise.md').read_text(encoding='utf-8')
BASE = json.loads(re.search(r'```json\n(.*?)```', DOC, re.S).group(1))


class Materia(unittest.TestCase):
    def barra(self, d, **k):
        return mm.calcular_barra(dict({'diametro_final_mm': d, 'comprimento_final_mm': 100, 'material': '1045'}, **k), P)

    def test_barra_sobe_para_a_proxima_bitola(self):
        self.assertEqual(self.barra(32)['bitola'], '1 3/4"')
        self.assertEqual(self.barra(50.8, sobremetal_diametro_mm=0)['bitola'], '2"')

    def test_barra_acima_do_catalogo(self):
        with self.assertRaises(mm.Erro):
            self.barra(300)

    def test_chapa(self):
        c = {'comprimento_final_mm': 100, 'largura_final_mm': 100, 'material': '1020'}
        self.assertEqual(mm.calcular_chapa(dict(c, espessura_final_mm=6.35), P)['bitola'], '1/4"')
        self.assertIn('aviso', mm.calcular_chapa(dict(c, espessura_final_mm=6), P))
        self.assertEqual(mm.calcular_chapa(dict(c, espessura_final_mm=15, usina_espessura=True), P)['bitola'], '1"')

    def test_tubo(self):
        t = {'diametro_externo_final_mm': 50.8, 'diametro_interno_final_mm': 44.8, 'comprimento_final_mm': 1000,
             'sobremetal_comprimento_mm': 0, 'material': '1020'}
        self.assertAlmostEqual(mm.calcular_tubo(t, P)['peso_unitario_kg'], 3.54, 2)
        with self.assertRaises(mm.Erro):
            mm.calcular_tubo(dict(t, usina_diametros=True), P)

    def test_dobra(self):
        # raio 0 e K 0,5: arco = pi/4 * espessura
        self.assertAlmostEqual(mm.calcular_dobra([50, 50], [90], 0, 2, 0.5, False)['desenvolvimento_mm'], 101.57, 2)
        self.assertAlmostEqual(mm.calcular_dobra([50, 50], [90], 0, 2, 0.5, True)['desenvolvimento_mm'], 97.57, 2)

    def test_grau(self):
        self.assertEqual(mm.grau('AISI 1045 Aço, trefilado'), mm.grau('SAE 1045'))
        self.assertNotEqual(mm.grau('AISI 304'), mm.grau('AISI 304L'))


class Conferencia(unittest.TestCase):
    def rodar(self, **muda):
        return mm.conferir(dict(copy.deepcopy(BASE), **muda), P)

    def test_exemplo_passa(self):
        self.assertEqual(self.rodar()[0], [])

    def test_pega_cota_errada(self):
        self.assertTrue(any('não fecham' in b for b in self.rodar(cadeia_comprimento={'total_mm': 210, 'parcelas_mm': [50, 100, 50]})[0]))
        self.assertTrue(any('peso' in b for b in self.rodar(peso_acabado_kg=2.6)[0]))

    def test_material_ausente_bloqueia(self):
        self.assertTrue(any('material' in b for b in self.rodar(material={'texto': None, 'origem': 'nao_especificado'})[0]))

    def test_maquina_desconhecida_avisa(self):
        self.assertTrue(any('cadastro' in v for v in self.rodar(operacoes=[{'nome': 'x', 'maquina': 'Torno Lunar'}])[1]))


if __name__ == '__main__':
    unittest.main()

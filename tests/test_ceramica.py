import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ceramica import core  # noqa: E402
from ceramica.server import criar_servidor  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_valida_e_resumo(self):
        p = core.peca_demo()
        self.assertIsNone(core.validar(p))
        r = core.resumir(p)
        self.assertEqual(r["temperatura_pico_c"], 1222)
        self.assertEqual(r["encolhimento_pct"], 12.0)
        self.assertAlmostEqual(r["altura_verde_cm"], 24 / 0.88, places=2)
        self.assertGreater(r["capacidade_l"], 1)
        self.assertEqual(r["avisos"], [])

    def test_perfil_base_bojo_boca(self):
        pts = core.perfil(core.peca_demo())
        self.assertEqual(pts[0], (0.0, 5.5))
        self.assertAlmostEqual(pts[-1][0], 24)
        self.assertAlmostEqual(pts[-1][1], 6.0)
        self.assertAlmostEqual(max(r for _h, r in pts), 9.0, delta=0.05)

    def test_encolhimento_por_argila(self):
        p = core.peca_demo()
        p["argila"] = "porcelana"
        self.assertGreater(core.resumir(p)["altura_verde_cm"], 24 / 0.88)

    def test_cronograma_e_horas(self):
        etapas = core.cronograma_queima("6")
        self.assertEqual(etapas[-2][2], 1222)  # pico do cone 6
        self.assertGreater(core.horas_queima("6"), core.horas_queima("06"))

    def test_avisos_esmalte_e_argila(self):
        p = core.peca_demo()
        p.update(argila="terracota", esmalte="verde cobre", cone="10")
        avisos = core.resumir(p)["avisos"]
        self.assertEqual(len(avisos), 2)

    def test_validacao(self):
        p = core.peca_demo()
        self.assertIsNotNone(core.validar({**p, "argila": "cimento"}))
        self.assertIsNotNone(core.validar({**p, "cone": "99"}))
        self.assertIsNotNone(core.validar({**p, "altura_cm": -1}))

    def test_svgs_deterministicos(self):
        p = core.peca_demo()
        self.assertEqual(core.perfil_svg(p), core.perfil_svg(p))
        self.assertEqual(core.grafico_svg(p), core.grafico_svg(p))
        self.assertIn("Vaso do Torno", core.perfil_svg(p))
        self.assertIn("1222", core.grafico_svg(p))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(self.base + caminho, timeout=5) as resp:
            return resp.status, resp.read().decode()

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo), {"ok": True, "agente": "ara888", "porta": 8880})

    def test_demo_e_post(self):
        status, corpo = self._get("/api/demo")
        self.assertIn("perfil_svg", corpo)
        req = urllib.request.Request(
            self.base + "/api/peca",
            data=json.dumps(core.peca_demo()).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("resumo", resp.read().decode())

    def test_pagina(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("prateleira", corpo)
        self.assertIn("FICHA DA PEÇA", corpo)


if __name__ == "__main__":
    unittest.main()

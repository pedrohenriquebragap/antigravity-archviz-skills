"""Testes do controlador sem servidor MCP. Os binários simulam apenas cabeçalhos."""

import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import workflow as wf


class WorkflowTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)
        self.d = self.p / ".archviz"
        self.info = wf.run(self.p, "iniciar", name="Galeria")
        for item in ["look", "base", "final"]:
            (self.p / (item + ".blend")).write_bytes(b"BLENDER" + item.encode() * 20)
        for item in ["look", "final"]:
            blend = (self.p / (item + ".blend")).read_bytes()
            (self.p / (item + ".json")).write_text(
                json.dumps(
                    {
                        "camera": "Cam",
                        "malhas": 1,
                        "total": 0,
                        "avisos": [],
                        "proximo": None,
                        "motor": "CYCLES",
                        "blend_sha256": hashlib.sha256(blend).hexdigest(),
                    }
                )
            )
        for item in ["neutra", "prova", "final"]:
            (self.p / (item + ".png")).write_bytes(
                (ROOT / "assets/galeria.png").read_bytes()
            )

    def sample(self, stage=None):
        stage = stage or self.info["etapa"]
        obj = json.loads(
            (ROOT / "examples/fluxo" / (stage + ".json")).read_text(encoding="utf8")
        )
        obj["rev"] = self.info["rev"]
        return obj

    def advance(self, n=1):
        for _ in range(n):
            self.info = wf.run(
                self.p, "aprovar", rev=self.info["rev"], report=self.sample()
            )

    def reject(self, obj):
        before = (self.d / "workflow.json").read_bytes()
        with self.assertRaises((ValueError, OSError)):
            wf.run(self.p, "aprovar", rev=self.info["rev"], report=obj)
        self.assertEqual(before, (self.d / "workflow.json").read_bytes())

    def test_motor_e_cobertura(self):
        obj = self.sample()
        obj["motor_entrega"] = "BLENDER_EEVEE"
        obj["auditoria"] = {
            "topologia": True,
            "ngons": True,
            "pares": [["P1", "Balcao"]],
        }
        self.info = wf.run(self.p, "aprovar", rev=0, report=obj)
        self.advance(3)
        self.reject(self.sample())
        for key, motor in (("look", "BLENDER_EEVEE_NEXT"), ("final", "BLENDER_EEVEE")):
            path = self.p / (key + ".json")
            report = json.loads(path.read_text())
            report["motor"] = motor
            path.write_text(json.dumps(report))
            self.reject(self.sample())
            report["auditoria"] = obj["auditoria"]
            path.write_text(json.dumps(report))
            self.advance()
        self.assertEqual(self.info["estado"], "concluído")

    def test_spec_opcoes(self):
        self.assertEqual(wf.run(self.p, "modelo")["motor_entrega"], "CYCLES")
        for patch in [
            {"motor_entrega": "WORKBENCH"},
            {"auditoria": {"ngons": "false"}},
            {"auditoria": {"pares": [["obj", "obj"]]}},
            {"auditoria": {"maniflod": True}},
            {
                "auditoria": {
                    "portas": [
                        {
                            "objeto": "P1",
                            "obstaculos": ["G"],
                            "angulo_graus": 90,
                            "passo_graus": 0,
                        }
                    ]
                }
            },
        ]:
            self.reject(dict(self.sample(), **patch))

    def test_migration(self):
        (self.d / "workflow.json").unlink()
        (self.d / "snapshot.json").write_bytes(b'{"base":true}')
        wf.state.save(
            self.d, "Galeria", 0, {"decisoes": ["Madeira"], "cotas_mm": {"altura": 450}}
        )
        old = {p: p.read_bytes() for p in self.d.iterdir()}
        for _ in range(2):
            self.assertEqual(wf.run(self.p, "iniciar")["etapa"], "spec")
        for file, original in old.items():
            self.assertEqual(file.read_bytes(), original)
        self.advance()
        self.assertEqual(wf.run(self.p, "iniciar")["etapa"], "plan")
        with self.assertRaises(ValueError):
            wf.run(self.p, "iniciar", name="Outro")

    def test_order_and_contract(self):
        self.reject(self.sample("plan"))
        self.reject(wf.run(self.p, "modelo"))
        for patch in [
            {"bloqueios": ["Falta referência"]},
            {"rev": 1},
            {"projeto": "X"},
            {"vistas": {}},
            {"cotas_mm": {"z": 1}},
            {"tolerancia_mm": 0},
            {"evidencias": {}},
            {"extra": True},
        ]:
            self.reject(dict(self.sample(), **patch))
        with self.assertRaises(ValueError):
            wf.run(self.p, "aprovar", rev=20, report=self.sample())

    def test_block(self):
        self.info = wf.run(self.p, "bloquear", 0, reason="Falta a altura")
        self.reject(self.sample())
        with self.assertRaises(ValueError):
            wf.run(self.p, "resolver", 1, reason="ok")
        self.info = wf.run(self.p, "resolver", 1, reason="Altura medida em 450 mm")
        self.advance()

    def test_geometry(self):
        self.advance(2)
        obj = self.sample()
        obj["medidas_mm"]["altura"] = 452
        self.reject(obj)
        obj["medidas_mm"]["altura"] = 451
        wf.run(self.p, "aprovar", 2, report=obj)

    def test_files(self):
        self.advance(2)
        for path in ["../inexistente", "/invalido", "look.json", ""]:
            obj = self.sample()
            obj["arquivos"]["modelo"] = path
            self.reject(obj)
        (self.p / "neutra.png").write_bytes(b"png")
        self.reject(self.sample())

    def test_review(self):
        self.advance(4)
        report = self.sample()
        report["arquivos"]["relatorio"] = "final.json"
        self.reject(report)
        path = self.p / "look.json"
        path.write_text(json.dumps(dict(json.loads(path.read_text()), total=2)))
        self.reject(self.sample())

    def test_delivery(self):
        self.advance(5)
        self.reject(dict(self.sample(), imagens={}))
        path = self.p / "final.png"
        image = path.read_bytes()
        path.write_bytes(image[:16] + (720).to_bytes(4, "big") + image[20:])
        self.reject(self.sample())
        path.write_bytes(image)
        self.advance()
        self.assertEqual(wf.run(self.p, "status")["estado"], "concluído")
        path.unlink()
        self.assertEqual(wf.run(self.p, "status")["estado"], "evidência inválida")

    def test_return(self):
        self.advance(6)
        self.info = wf.run(self.p, "voltar", 6, "build", "Corrigir um encaixe")
        self.assertEqual(self.info["aprovadas"], ["spec", "plan"])
        self.assertEqual(len(wf.run(self.p, "historico")["historico"]), 7)
        self.reject(dict(self.sample(), rev=2))
        self.advance(4)
        self.assertEqual(self.info["estado"], "concluído")

    def test_invalidated(self):
        self.advance(5)
        with (self.p / "base.blend").open("ab") as file:
            file.write(b"changed")
        self.reject(self.sample())
        with self.assertRaises(ValueError):
            wf.run(self.p, "voltar", 5, "lookdev", "A cena mudou")
        self.assertEqual(
            wf.run(self.p, "voltar", 5, "build", "A base mudou")["etapa"], "build"
        )

    def test_corrupt_png(self):
        self.advance(2)
        image = self.p / "neutra.png"
        data = bytearray(image.read_bytes())
        data[len(data) // 2] ^= 1
        image.write_bytes(data)
        self.reject(self.sample())

    def test_same_file(self):
        self.advance(3)
        obj = self.sample()
        obj["arquivos"]["cena"] = "base.blend"
        self.reject(obj)

    def test_form_resume(self):
        self.advance(2)
        form = wf.run(self.p, "modelo")
        self.assertEqual(form["etapa"], "build")
        self.assertEqual(form["rev"], 2)
        self.assertEqual(set(form["medidas_mm"]), {"largura", "profundidade", "altura"})
        with self.assertRaises(ValueError):
            wf.run(self.p, "voltar", 2, "render", "Destino ainda pendente")

    def test_lock(self):
        (self.d / "state.lock").touch()
        with self.assertRaises(FileExistsError):
            wf.run(self.p, "aprovar", 0, report=self.sample())


if __name__ == "__main__":
    main()

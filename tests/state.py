"""Testes da memória local sem acesso ao Blender."""

import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

api = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/state.py"))


class StateTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = api["folder"](tmp.name)
        self.initial = api["save"](self.folder, "sala")

    def test_preservacao(self):
        with self.assertRaises(FileExistsError):
            api["save"](self.folder, "sala")
        for name, rev, patch in [
            ("outro", 0, {"cena": "A"}),
            ("sala", 1, {"cena": "B"}),
            ("sala", 0, {"schema": 0}),
            ("sala", 0, {"pendencias": [1]}),
            ("sala", 0, {"cotas_mm": {"a": float("nan")}}),
            ("sala", 0, {"cena": "a" * 2500}),
        ]:
            with self.assertRaises(ValueError):
                api["save"](self.folder, name, rev, patch)
        self.assertEqual(api["read"](self.folder), self.initial)

    def test_revisao(self):
        api["save"](self.folder, "sala", 0, {"cotas_mm": {"altura": 450}})
        api["save"](self.folder, "sala", 1, {"decisoes": ["Cerâmica"]})
        item = api["read"](self.folder)
        self.assertEqual(item["revisao"], 2)
        self.assertEqual(item["cotas_mm"], {"altura": 450})
        with self.assertRaises(ValueError):
            api["save"](self.folder, "sala", 0, {"cena": "A"})

    def test_lock(self):
        (self.folder / "state.lock").touch()
        with self.assertRaises(FileExistsError):
            api["save"](self.folder, "sala", 0, {"cena": "A"})
        self.assertEqual(api["read"](self.folder), self.initial)


if __name__ == "__main__":
    main()

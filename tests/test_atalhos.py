import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import atalhos
import workflow


class AtalhosTest(TestCase):
    def test_install_and_remove(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(Path, "home", return_value=Path(tmp)),
            redirect_stdout(StringIO()),
        ):
            project = Path(tmp) / "obra teste"
            project.mkdir()
            plugin = Path(tmp) / ".gemini/config/plugins/archviz"
            for key in atalhos.COMMANDS:
                path = plugin / "skills" / key / "SKILL.md"
                path.parent.mkdir(parents=True)
                path.write_bytes((ROOT / "skills" / key / "SKILL.md").read_bytes())
            self.assertEqual(
                workflow.run(project, "iniciar", name="Sala")["proximo"],
                "/archviz:spec",
            )
            atalhos.install(project)
            atalhos.install(project)
            self.assertEqual(
                workflow.run(project, "status")["proximo"], "/archviz-spec"
            )
            paths = list(project.glob(".agents/skills/*/SKILL.md"))
            self.assertEqual(len(paths), 7)
            original = paths[0].read_bytes()
            paths[0].write_text("personalizado")
            for remove in (False, True):
                with self.assertRaises(FileExistsError):
                    atalhos.install(project, remove)
                self.assertEqual(paths[0].read_text(), "personalizado")
            paths[0].write_bytes(original)
            atalhos.install(project, True)
            self.assertFalse(any(p.exists() for p in paths))
            self.assertEqual(
                workflow.run(project, "status")["proximo"], "/archviz:spec"
            )


if __name__ == "__main__":
    main()

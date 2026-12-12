import json
import runpy
import shutil
import tempfile
import unittest
from pathlib import Path

module = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/check-assemblies"))
check = module["check"]


class AssemblyRules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.assets = Path(folder.name)
        for pattern in ("*.asmdef", "csc.rsp"):
            for source in module["ROOT"].rglob(pattern):
                destination = self.assets / source.relative_to(module["ROOT"])
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)

    def replace(self, name, **fields):
        path = next(self.assets.rglob(f"NachosRumble.{name}.asmdef"))
        spec = json.loads(path.read_text())
        spec.update(fields)
        path.write_text(json.dumps(spec))

    def test_current_project(self):
        check(self.assets)

    def test_engine_flag(self):
        self.replace("Core", noEngineReferences=False)
        with self.assertRaisesRegex(ValueError, "engine references"):
            check(self.assets)

    def test_engine_dependency(self):
        self.replace("Simulation", references=["UnityEngine.CoreModule"])
        with self.assertRaisesRegex(ValueError, "external reference"):
            check(self.assets)

    def test_cycle(self):
        self.replace("Net", references=["NachosRumble.Presentation"])
        self.replace("Presentation", references=["NachosRumble.Net"])
        with self.assertRaisesRegex(ValueError, "assembly cycle"):
            check(self.assets)

    def test_adapter_isolation(self):
        self.replace("Net", references=["NachosRumble.Presentation"])
        with self.assertRaisesRegex(ValueError, "forbidden dependency"):
            check(self.assets)

    def test_warnings_as_errors(self):
        (self.assets / "Scripts/Core/csc.rsp").write_text("-warn:4\n")
        with self.assertRaisesRegex(ValueError, "warnings must be errors"):
            check(self.assets)


if __name__ == "__main__":
    unittest.main()

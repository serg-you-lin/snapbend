# tests/test_index.py
"""docs/INDEX.md aggiornato e regola di dipendenza rispettata (`tests/gen_index.py --check`)."""

import ast
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestCodeIndex(unittest.TestCase):

    def test_indice_aggiornato_e_layer_puliti(self):
        run = subprocess.run([sys.executable, str(ROOT / "tests" / "gen_index.py"), "--check"],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr
                         + "\n→ python tests/gen_index.py, poi guarda la sezione Dependency rule")

    def test_the_reading_of_a_flat_part_never_imports_the_operations(self):
        """`flat/edit/` changes what the rest of `flat/` reads (MAP.md D103);
        only `flat/__init__.py`, the public names, sees both. `gen_index`
        checks the first level of the package only."""
        flat = ROOT / "snapbend" / "flat"
        for path in flat.rglob("*.py"):
            if (flat / "edit") in path.parents or path == flat / "__init__.py":
                continue
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom):
                    names = [f"{node.module or ''}.{alias.name}" for alias in node.names]
                elif isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                else:
                    continue
                for name in names:
                    self.assertNotIn("edit", name.split("."), f"{path.name}:{node.lineno}")


if __name__ == "__main__":
    unittest.main()

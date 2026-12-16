import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
HANDLE = runpy.run_path(str(ROOT / "scripts/action-mode-hook.py"))["handle"]
SKILL = ROOT / "plugins/coding-workflows/skills/action-mode/SKILL.md"


class ActionModeHookTests(unittest.TestCase):
    def test_activation_loads_full_skill_and_persists_until_stopped(self):
        with TemporaryDirectory() as temporary:
            directory = Path(temporary)
            skill = SKILL.read_text(encoding="utf-8")
            (directory / "SKILL.md").write_text(skill, encoding="utf-8")

            def submit(prompt, session="first"):
                return HANDLE({"prompt": prompt, "session_id": session}, directory)

            self.assertEqual({}, submit('Explain "turn on action mode".'))
            for prompt in ("Turn on action mode. Give me the next command.", "What are comets?"):
                output = submit(prompt)["hookSpecificOutput"]["additionalContext"]
                self.assertTrue(output.endswith(skill))
            self.assertEqual({}, submit("What are comets?", "second"))
            self.assertIn("is off", submit("normal mode")["hookSpecificOutput"]["additionalContext"])
            self.assertEqual({}, submit("What are comets?"))
            (directory / "SKILL.md").unlink()
            self.assertEqual("block", submit("turn on action mode")["decision"])
            self.assertEqual({}, submit("What are comets?"))

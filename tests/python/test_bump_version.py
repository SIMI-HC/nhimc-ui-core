from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.bump_version import FILES, bump

ROOT = Path(__file__).resolve().parents[2]


class BumpVersionTests(unittest.TestCase):
    def test_every_listed_file_carries_the_current_version(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        for name in FILES:
            self.assertIn(version, (ROOT / name).read_text(encoding="utf-8"), name)

    def test_readme_shows_the_version_pinned_prompt_that_the_bump_keeps_current(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"https://raw.githubusercontent.com/SIMI-HC/nhimc-ui-core/v{version}/bootstrap.md", readme)

    def test_bump_rewrites_every_file_and_refuses_an_older_version(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        major, minor, patch = map(int, version.split("."))
        newer = f"{major}.{minor}.{patch + 1}"
        with tempfile.TemporaryDirectory() as folder:
            temporary = Path(folder)
            for name in FILES:
                (temporary / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, temporary / name)
            with self.assertRaises(ValueError):
                bump(temporary, version)
            self.assertEqual(list(FILES), bump(temporary, newer))
            self.assertEqual(newer, (temporary / "VERSION").read_text(encoding="utf-8").strip())
            readme = (temporary / "README.md").read_text(encoding="utf-8")
            self.assertIn(f"/v{newer}/bootstrap.md", readme)
            self.assertNotIn(f"/v{version}/bootstrap.md", readme)


if __name__ == "__main__":
    unittest.main()

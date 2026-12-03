from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
# every pinned release reference: jsDelivr "nhimc-ui-core@v2.3.0/", githack ".../nhimc-ui-core/v2.3.0/"
PINNED = re.compile(r"nhimc-ui-core(?:@|/)v(\d+\.\d+\.\d+)(?=/)")
SKIPPED = {"CHANGELOG.md"}
RUNTIME_REF = re.compile(r"nhimc-ui-core@([^/\s]+)/dist/nhimc-web\.js")
PROMPT_FILES = ("README.md", "bootstrap.md", "guide/nhimc-design-guide.html", "guide/nhimc-design-guide-easy.html")


class VersionReferenceTests(unittest.TestCase):
    def test_every_pinned_release_reference_matches_version(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        stale = []
        for name in filter(None, tracked):
            path = ROOT / name
            if path.name in SKIPPED or name.startswith(("vendor/", "tests/")) or path.suffix not in {".md", ".json", ".html", ".js", ".py", ".cmd"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            stale += [f"{name}: v{found}" for found in PINNED.findall(text) if found != version]
        self.assertEqual([], stale, f"pinned references must equal VERSION {version}")

    def test_web_chats_build_an_offline_file_instead_of_loading_the_runtime(self):
        # the Web Runtime needs the internet (jsDelivr), so a screen made with it cannot open without it
        for name in ("bootstrap.md", "README.md", "skills/nhimc-worktool/SKILL.md", "NHIMC.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertEqual([], RUNTIME_REF.findall(text), f"{name} must not send a web chat to the Web Runtime")
            self.assertNotIn('<script src="https://cdn.jsdelivr.net', text, name)
        bootstrap = (ROOT / "bootstrap.md").read_text(encoding="utf-8")
        for phrase in ("https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip", "build_single_html.py", "내부망", "UNSUPPORTED", "git fetch -q --depth 1", "tag v<문서 버전>", "클론이 아닙니다", "준비 단계에서 바로 스킬 저장 카드를 띄웁니다", "**판정 순서.**", "“파일 생성 및 편집”", "“파일 생성 중 인터넷 사용”"):
            self.assertIn(phrase, bootstrap)

    def test_bootstrap_states_its_own_version(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        found = re.findall(r"\*\*문서 버전: (\d+\.\d+\.\d+)\*\*", (ROOT / "bootstrap.md").read_text(encoding="utf-8"))
        self.assertEqual([version], found)

    def test_web_edition_is_current_version_free_and_self_contained(self):
        from scripts.build_start_md import OUTPUTS, render

        expected = render(ROOT)
        for name in OUTPUTS:
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertEqual(expected, text, f"{name} is stale: run python scripts/build_start_md.py")
            self.assertIsNone(re.search(r"\d+\.\d+\.\d+", text), f"{name} must stay version-free: a cached copy must never be wrong")
        text = expected
        self.assertIn("git ls-remote --tags --sort=-v:refname", text)
        self.assertIn("/<태그>/bootstrap.md", text)
        self.assertIn("https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip", text)
        self.assertIn("git fetch -q --depth 1 https://github.com/SIMI-HC/nhimc-ui-core.git main", text)
        self.assertIn("스킬 저장 카드", text)
        self.assertIn("**판정 순서.**", text)
        self.assertIn("“파일 생성 중 인터넷 사용”", text)
        self.assertIn("build_single_html.py", text)
        for name in ("dashboard", "hospital", "ambulance", "bar-chart"):
            self.assertIn(f"`{name}`", text)
        # a web chat cannot open another file: nothing in the edition may depend on one
        for needle in ("vendor/", "add_canonical_icon", "rules/layout.md"):
            self.assertNotIn(needle, text, needle)

    def test_bootstrap_lists_every_registered_icon(self):
        sprite = (ROOT / "vendor/nhimc-design/icons/nhimc-icons.svg").read_text(encoding="utf-8")
        names = re.findall(r'<symbol[^>]*\bid="([^"]+)"', sprite)
        text = (ROOT / "bootstrap.md").read_text(encoding="utf-8")
        listed = re.findall(r"`([a-z0-9-]+)`", text.split("## 등록된 아이콘", 1)[1].split("\n", 1)[1].split("\n## ", 1)[0])
        self.assertEqual(names, listed, "bootstrap.md icon list must equal the sprite: a web chat cannot open vendor/")

    def test_first_prompt_is_one_version_free_url(self):
        # users paste one fixed URL (unchanged for every release)
        alias = "https://raw.githubusercontent.com/SIMI-HC/nhimc-ui-core/main/bootstrap.md"
        for name in PROMPT_FILES:
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(alias, text, name)
            self.assertNotIn("bootstrap.md?v=", text, name)
            self.assertNotIn("VERSION?v=", text, name)


if __name__ == "__main__":
    unittest.main()

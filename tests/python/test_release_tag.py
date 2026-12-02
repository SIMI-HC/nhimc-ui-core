from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import release_tag
from scripts.release_tag import cdn_runtime_urls, create_and_push_tag, expected_tag, tag_exists


def _git(root: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *arguments], cwd=root, capture_output=True, text=True, check=True
    )


class ReleaseTagTests(unittest.TestCase):
    def _repo(self) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "test@example.com")
        _git(root, "config", "user.name", "Test")
        (root / "VERSION").write_text("1.2.3\n", encoding="utf-8")
        _git(root, "add", "VERSION")
        _git(root, "commit", "-q", "-m", "initial")
        return root

    def test_expected_tag_is_v_prefixed_version(self):
        root = self._repo()
        self.assertEqual("v1.2.3", expected_tag(root))

    def test_tag_exists_is_false_before_tagging_and_true_after(self):
        root = self._repo()
        self.assertFalse(tag_exists(root, "v1.2.3"))
        _git(root, "tag", "v1.2.3")
        self.assertTrue(tag_exists(root, "v1.2.3"))

    def test_create_and_push_tag_creates_a_tag_at_head(self):
        with tempfile.TemporaryDirectory() as bare_folder:
            bare = Path(bare_folder) / "origin.git"
            _git(Path(bare_folder), "init", "-q", "--bare", str(bare))
            root = self._repo()
            _git(root, "remote", "add", "origin", str(bare))
            create_and_push_tag(root, "v1.2.3", remote="origin")
            self.assertTrue(tag_exists(root, "v1.2.3"))
            remote_tags = _git(root, "ls-remote", "--tags", "origin").stdout
            self.assertIn("refs/tags/v1.2.3", remote_tags)

    def test_create_and_push_tag_is_a_noop_when_already_correct(self):
        with tempfile.TemporaryDirectory() as bare_folder:
            bare = Path(bare_folder) / "origin.git"
            _git(Path(bare_folder), "init", "-q", "--bare", str(bare))
            root = self._repo()
            _git(root, "remote", "add", "origin", str(bare))
            create_and_push_tag(root, "v1.2.3", remote="origin")
            create_and_push_tag(root, "v1.2.3", remote="origin")
            self.assertTrue(tag_exists(root, "v1.2.3"))

    def test_create_and_push_tag_refuses_to_move_an_existing_tag(self):
        root = self._repo()
        _git(root, "tag", "v1.2.3")
        (root / "other.txt").write_text("x", encoding="utf-8")
        _git(root, "add", "other.txt")
        _git(root, "commit", "-q", "-m", "second")
        with self.assertRaisesRegex(ValueError, "already points at a different commit"):
            create_and_push_tag(root, "v1.2.3", remote="origin")


class CdnUrlTests(unittest.TestCase):
    def test_runtime_urls_are_the_pinned_tag_and_the_major_range(self):
        self.assertEqual(
            [
                "https://cdn.jsdelivr.net/gh/SIMI-HC/nhimc-ui-core@v2.4.1/dist/nhimc-web.js",
                "https://cdn.jsdelivr.net/gh/SIMI-HC/nhimc-ui-core@2/dist/nhimc-web.js",
            ],
            cdn_runtime_urls("2.4.1"),
        )


class CdnDocumentUrlTests(unittest.TestCase):
    def test_documents_are_the_two_files_web_ais_read_without_a_version(self):
        self.assertEqual(
            [
                ("https://cdn.jsdelivr.net/gh/SIMI-HC/nhimc-ui-core/bootstrap.md", "bootstrap.md"),
                ("https://cdn.jsdelivr.net/gh/SIMI-HC/nhimc-ui-core/NHIMC.md", "NHIMC.md"),
            ],
            release_tag.cdn_document_urls(),
        )

    def test_a_crlf_checkout_still_matches_what_the_cdn_serves(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "dist").mkdir()
            for name in ("dist/nhimc-web.js", "bootstrap.md", "NHIMC.md"):
                (Path(folder) / name).write_bytes(b"a\r\nb")
            with mock.patch.object(release_tag, "_get", lambda url, timeout: b"a\nb"):
                self.assertEqual([], release_tag.refresh_cdn(Path(folder), "2.4.1", attempts=1, wait=0))


class RefreshCdnTests(unittest.TestCase):
    def _run(self, fetch):
        import tempfile
        import urllib.error
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "dist").mkdir()
            (Path(folder) / "dist/nhimc-web.js").write_bytes(b"runtime")
            (Path(folder) / "bootstrap.md").write_bytes(b"runtime")
            (Path(folder) / "NHIMC.md").write_bytes(b"runtime")
            with mock.patch.object(release_tag, "_get", fetch):
                return release_tag.refresh_cdn(Path(folder), "2.4.1", attempts=2, wait=0)

    def test_matching_bytes_are_fine(self):
        self.assertEqual([], self._run(lambda url, timeout: b"runtime"))

    def test_a_404_or_an_old_file_is_stale(self):
        import urllib.error
        def fetch(url, timeout):
            if "purge." in url:
                return b"{}"
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        self.assertEqual(["stale"] * 4, [reason for _, reason in self._run(fetch)])

    def test_a_network_failure_is_unreachable_not_stale(self):
        import urllib.error
        def fetch(url, timeout):
            raise urllib.error.URLError("certificate verify failed")
        self.assertEqual(["unreachable"] * 4, [reason for _, reason in self._run(fetch)])


ROOT = Path(__file__).resolve().parents[2]


class SkillZipTests(unittest.TestCase):
    def test_skill_zip_is_the_skill_folder_of_the_tag_with_lf_line_endings(self):
        import zipfile

        with tempfile.TemporaryDirectory() as folder:
            path = release_tag.build_skill_zip(ROOT, "v2.6.0", Path(folder) / "skill.zip")
            with zipfile.ZipFile(path) as built:
                names = built.namelist()
                self.assertEqual({"nhimc-worktool"}, {name.split("/")[0] for name in names})
                self.assertIn("nhimc-worktool/SKILL.md", names)
                self.assertEqual("2.6.0", built.read("nhimc-worktool/resources/VERSION").decode().strip())
                self.assertNotIn(b"\r\n", built.read("nhimc-worktool/SKILL.md"))
                for folder_name in ("registry", "scripts", "guide", "vendor", "src"):
                    self.assertTrue(any(name.startswith(f"nhimc-worktool/resources/{folder_name}/") for name in names), folder_name)

    def _publish(self, release_exists: bool) -> list[list[str]]:
        calls = []

        def run(command, **_):
            calls.append(command)
            code = 0 if (command[:3] != ["gh", "release", "view"] or release_exists) else 1
            return subprocess.CompletedProcess(command, code, "", "")

        with mock.patch.object(release_tag, "build_skill_zip", lambda root, tag, output: output):
            self.assertEqual(release_tag.SKILL_ZIP_URL, release_tag.publish_skill_zip(ROOT, "v9.9.9", run=run))
        return calls

    def test_a_new_release_is_created_as_latest_with_the_fixed_asset_name(self):
        create = self._publish(release_exists=False)[-1]
        self.assertEqual(["gh", "release", "create", "v9.9.9"], create[:4])
        self.assertTrue(create[4].endswith("nhimc-worktool.zip"))
        self.assertIn("--latest", create)

    def test_an_existing_release_gets_the_asset_replaced(self):
        upload = self._publish(release_exists=True)[-1]
        self.assertEqual(["gh", "release", "upload", "v9.9.9"], upload[:4])
        self.assertIn("--clobber", upload)

    def test_the_download_url_always_points_at_the_latest_release(self):
        self.assertEqual(
            "https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip", release_tag.SKILL_ZIP_URL
        )


if __name__ == "__main__":
    unittest.main()

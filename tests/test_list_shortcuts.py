"""Exercise the shortcut report in isolated Git repositories."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "list_shortcuts.py"


class ShortcutReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def track(self, *names):
        subprocess.run(["git", "add", "--", *names], cwd=self.root, check=True)

    def scan(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              text=True, capture_output=True, check=False)

    def test_valid_sorted_filters_and_clean_tree(self):
        self.write("z.ps1", b"# shortcut: cache once | revisit: input changes\n")
        self.write("src/a.js", b"// shortcut: use memory | revisit: size exceeds 1 GB\n")
        self.write("clean.py", b"print('clean')\n")
        self.track("z.ps1", "src/a.js", "clean.py")
        result = self.scan("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "src/a.js:1: use memory | revisit: size exceeds 1 GB\n"
                         "z.ps1:1: cache once | revisit: input changes\n")
        self.assertEqual(self.scan("src").stdout,
                         "src/a.js:1: use memory | revisit: size exceeds 1 GB\n")
        for selection in ("clean.py", "no-such-path"):
            result = self.scan("--check", selection)
            self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_mutation_and_malformed_markers(self):
        self.write("sample.py", b"# shortcut: load rows | revisit: size exceeds 100 MB\n")
        self.track("sample.py")
        self.assertEqual(self.scan("--check").returncode, 0)
        self.write("sample.py", b"# shortcut: load rows | revisit: \n"
                   b"# shortcut: | revisit: size grows\n# shortcut: no separator\n")
        result = self.scan("--check")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "sample.py:1: malformed shortcut marker\n"
                         "sample.py:2: malformed shortcut marker\n"
                         "sample.py:3: malformed shortcut marker\n")
        self.assertEqual(self.scan().returncode, 0)

    def test_skips_untracked_ignored_binary_and_other_extensions(self):
        self.write(".gitignore", b"ignored.py\n")
        self.write("ignored.py", b"# shortcut: ignored\n")
        self.write("untracked.py", b"# shortcut: untracked\n")
        self.write("binary.py", b"\0# shortcut: binary\n")
        self.write("invalid.py", b"\xff# shortcut: invalid\n")
        self.write("notes.txt", b"# shortcut: unsupported\n")
        self.track(".gitignore", "binary.py", "invalid.py", "notes.txt")
        result = self.scan("--check")
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_rejects_paths_outside_repository(self):
        for path in ("../outside.py", "/outside.py", "C:/outside.py", "C:relative.py"):
            result = self.scan("--check", path)
            self.assertEqual(result.returncode, 2)
            self.assertIn("path must be repository-relative", result.stderr)

    def test_skips_tracked_symlinks_and_symlinked_parents(self):
        self.write("target.py", b"# shortcut: untracked target\n")
        (self.root / "linked.py").symlink_to("target.py")
        (self.root / "git-link.py").symlink_to(".git/config")
        self.write("source/item.py", b"# normal file\n")
        self.track("linked.py", "git-link.py", "source/item.py")
        (self.root / "source/item.py").unlink()
        (self.root / "source").rmdir()
        self.write("redirect/item.py", b"# shortcut: redirected file\n")
        (self.root / "source").symlink_to("redirect", target_is_directory=True)
        result = self.scan("--check")
        self.assertEqual((result.returncode, result.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()

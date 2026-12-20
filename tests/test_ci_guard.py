"""Build isolation: ordinary pushes must not compile a PS5 payload."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILD = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
STATIC = (ROOT / ".github/workflows/static-checks.yml").read_text(encoding="utf-8")


def triggers(source):
    section = source.split("on:\n", 1)[1].split("\npermissions:", 1)[0]
    return set(re.findall(r"^  ([a-z_]+):", section, flags=re.MULTILINE))


class NoAutomaticPs5Build(unittest.TestCase):
    def test_build_requires_explicit_request_release_or_dispatch(self):
        self.assertEqual(triggers(BUILD),
                         {"workflow_dispatch", "release", "push"})
        push_section = BUILD.split("  push:\n", 1)[1].split(
            "  release:\n", 1)[0]
        self.assertIn("branches: [main]", push_section)
        self.assertIn("paths:\n      - .github/build-request-1360.txt",
                      push_section)
        self.assertNotIn("paths-ignore", push_section)
        self.assertIn("run: make -j", BUILD)
        self.assertIn("python3 -m unittest discover", BUILD)

    def test_pushes_only_run_lightweight_contracts(self):
        self.assertEqual(
            triggers(STATIC), {"workflow_dispatch", "push", "pull_request"})
        self.assertIn("python3 -m unittest discover -s tests -p 'test_*.py' -v",
                      STATIC)
        self.assertNotIn("make -j", STATIC)
        self.assertNotIn("ps5-payload-sdk", STATIC)
        self.assertNotIn("submodules: recursive", STATIC)


if __name__ == "__main__":
    unittest.main()

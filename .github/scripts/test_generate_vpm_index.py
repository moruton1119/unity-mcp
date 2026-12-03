#!/usr/bin/env python3
"""Regression tests for fork VPM index generation using only temporary fixtures."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("generate_vpm_index.py")


class GenerateVpmIndexTests(unittest.TestCase):
    def write_package(self, directory: Path, version: str) -> Path:
        path = directory / "package.json"
        path.write_text(json.dumps({"name": "com.coplaydev.unity-mcp", "version": version}), encoding="utf-8")
        return path

    def run_generator(self, directory: Path, package: Path, tag_ref: str, existing: Path | None = None):
        output = directory / "docs" / "index.json"
        command = [
            sys.executable,
            str(SCRIPT),
            "--tag-ref", tag_ref,
            "--package", str(package),
            "--output", str(output),
            "--repository-url", "https://moruton1119.github.io/unity-mcp/index.json",
            "--release-url-prefix", "https://github.com/moruton1119/unity-mcp/releases/download",
        ]
        if existing is not None:
            command.extend(["--existing-index", str(existing)])
        return subprocess.run(command, text=True, capture_output=True), output

    def test_matching_fork_tag_adds_manifest_without_rewriting_version(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result, output = self.run_generator(
                directory, self.write_package(directory, "10.3.0"), "refs/tags/fork/v10.3.0"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            listing = json.loads(output.read_text(encoding="utf-8"))
            package = listing["packages"]["com.coplaydev.unity-mcp"]["versions"]["10.3.0"]
            self.assertEqual(package["version"], "10.3.0")
            self.assertEqual(
                package["url"],
                "https://github.com/moruton1119/unity-mcp/releases/download/"
                "fork/v10.3.0/com.coplaydev.unity-mcp-10.3.0.zip",
            )

    def test_mismatched_tag_fails_before_creating_listing(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result, output = self.run_generator(
                directory, self.write_package(directory, "10.3.1-beta.11"), "refs/tags/fork/v10.3.0"
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("must match", result.stderr)
            self.assertFalse(output.exists())

    def test_existing_listing_is_preserved_while_wrong_version_is_corrected(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            existing = directory / "existing-index.json"
            existing.write_text(
                json.dumps(
                    {
                        "name": "Existing fork listing",
                        "packages": {
                            "com.coplaydev.unity-mcp": {
                                "versions": {
                                    "10.2.0": {"name": "com.coplaydev.unity-mcp", "version": "10.2.0"},
                                    "10.3.0": {"name": "com.coplaydev.unity-mcp", "version": "10.3.1-beta.11"},
                                }
                            }
                        },
                    }
                ),
                encoding="utf-8",
            )
            result, output = self.run_generator(
                directory,
                self.write_package(directory, "10.3.0"),
                "refs/tags/fork/v10.3.0",
                existing,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            listing = json.loads(output.read_text(encoding="utf-8"))
            versions = listing["packages"]["com.coplaydev.unity-mcp"]["versions"]
            self.assertEqual(versions["10.2.0"]["version"], "10.2.0")
            self.assertEqual(versions["10.3.0"]["version"], "10.3.0")
            self.assertEqual(listing["name"], "Existing fork listing")

    def test_missing_specified_existing_listing_fails_without_writing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result, output = self.run_generator(
                directory,
                self.write_package(directory, "10.3.0"),
                "refs/tags/fork/v10.3.0",
                directory / "missing-index.json",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing-index.json", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

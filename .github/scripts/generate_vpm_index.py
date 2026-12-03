#!/usr/bin/env python3
"""Build the VPM listing for a fork-only release tag without altering a manifest."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FORK_TAG = re.compile(r"^refs/tags/fork/v(?P<version>[0-9A-Za-z.+-]+)$")


def release_version(tag_ref: str) -> str:
    match = FORK_TAG.fullmatch(tag_ref)
    if not match:
        raise ValueError(
            "release tags must use refs/tags/fork/v<package-version>; "
            f"received {tag_ref!r}"
        )
    return match.group("version")


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag-ref", required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--existing-index", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository-url", required=True)
    parser.add_argument("--release-url-prefix", required=True)
    args = parser.parse_args()

    try:
        tag_version = release_version(args.tag_ref)
        package = load_json(args.package)
        package_version = package.get("version")
        if package_version != tag_version:
            raise ValueError(
                "release tag version and MCPForUnity/package.json version must match: "
                f"tag={tag_version!r}, package={package_version!r}"
            )
        if not package.get("name"):
            raise ValueError("MCPForUnity/package.json must define name")

        listing: dict = {}
        if args.existing_index and args.existing_index.is_file():
            listing = load_json(args.existing_index)

        listing.setdefault("name", "Moruton Laboratory (unity-mcp fork)")
        listing.setdefault("author", "moruton1119")
        listing["id"] = args.repository_url
        listing["url"] = args.repository_url
        packages = listing.setdefault("packages", {})
        versions = packages.setdefault(package["name"], {}).setdefault("versions", {})

        tag_name = args.tag_ref.removeprefix("refs/tags/")
        archive_name = f"{package['name']}-{package_version}.zip"
        package["url"] = f"{args.release_url_prefix}/{tag_name}/{archive_name}"
        versions[package_version] = package

        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8") as destination:
            json.dump(listing, destination, indent=2)
            destination.write("\n")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"VPM index generation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

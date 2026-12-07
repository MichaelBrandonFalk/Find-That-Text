from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen


REPO = "MichaelBrandonFalk/Find-That-Text"
PATTERNS = (
    (re.compile(r"Find-That-Text-v(\d+\.\d+\.\d+)-macOS-Apple-Silicon\.dmg"), "macos", "arm64", "dmg"),
    (re.compile(r"Find-That-Text-v(\d+\.\d+\.\d+)-Windows-x64\.zip"), "windows", "x64", "zip"),
    (re.compile(r"Find-That-Text-v(\d+\.\d+\.\d+)-Linux-x64\.tar\.gz"), "linux", "x64", "tar.gz"),
)


def request(url: str, method: str = "GET"):
    return urlopen(Request(url, method=method, headers={"Accept": "application/vnd.github+json", "User-Agent": "Find-That-Text-release-manifest"}), timeout=30)


def build_manifest(releases: list[dict]) -> dict:
    selected = {}
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue
        for asset in release.get("assets", []):
            for pattern, os_name, arch, fmt in PATTERNS:
                match = pattern.fullmatch(asset["name"])
                if not match or release.get("tag_name") != f"v{match.group(1)}":
                    continue
                digest = asset.get("digest", "")
                url = asset.get("browser_download_url", "")
                if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
                    raise ValueError(f"Missing SHA-256 for {asset['name']}")
                if url != f"https://github.com/{REPO}/releases/download/v{match.group(1)}/{asset['name']}":
                    raise ValueError(f"Unexpected download URL for {asset['name']}: {url}")
                record = {"version": match.group(1), "os": os_name, "arch": arch,
                          "format": fmt, "url": url, "sha256": digest.removeprefix("sha256:")}
                key = (os_name, arch, fmt)
                if key not in selected or tuple(map(int, record["version"].split("."))) > tuple(map(int, selected[key]["version"].split("."))):
                    selected[key] = record
    if set(selected) != {(os_name, arch, fmt) for _, os_name, arch, fmt in PATTERNS}:
        raise ValueError(f"Incomplete desktop release set: {list(selected)}")
    return {"schemaVersion": 1, "appId": "find-that-text", "name": "Find That Text",
            "downloads": [selected[key] for key in (("macos", "arm64", "dmg"), ("windows", "x64", "zip"), ("linux", "x64", "tar.gz"))]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("site/sweet-suite-release.json"))
    args = parser.parse_args()
    with request(f"https://api.github.com/repos/{REPO}/releases?per_page=100") as response:
        releases = json.load(response)
    manifest = build_manifest(releases)
    for record in manifest["downloads"]:
        with request(record["url"], method="HEAD") as response:
            if response.status != 200:
                raise ValueError(f"Download URL failed: {record['url']}")
    args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

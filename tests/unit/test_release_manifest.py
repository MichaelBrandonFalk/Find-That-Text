from scripts.generate_sweet_suite_manifest import build_manifest


def asset(version: str, suffix: str) -> dict:
    name = f"Find-That-Text-v{version}-{suffix}"
    return {
        "name": name,
        "digest": "sha256:" + "a" * 64,
        "browser_download_url": f"https://github.com/MichaelBrandonFalk/Find-That-Text/releases/download/v{version}/{name}",
    }


def test_manifest_uses_latest_available_build_per_platform() -> None:
    releases = [
        {"tag_name": "v1.8.1", "assets": [asset("1.8.1", "Windows-x64.zip"), asset("1.8.1", "Linux-x64.tar.gz")]},
        {"tag_name": "v1.8.0", "assets": [asset("1.8.0", "macOS-Apple-Silicon.dmg"), asset("1.8.0", "Windows-x64.zip"), asset("1.8.0", "SHA256.txt")]},
    ]
    manifest = build_manifest(releases)
    assert manifest["appId"] == "find-that-text"
    assert [(record["os"], record["version"]) for record in manifest["downloads"]] == [
        ("macos", "1.8.0"), ("windows", "1.8.1"), ("linux", "1.8.1")
    ]

"""Check the latest GitHub release asset used by Marketplace and HACS."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "allanpersson/hacs-EventCountdown")
TOKEN = os.environ.get("GITHUB_TOKEN")
ASSET_NAME = "event_countdown.zip"


def _headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {
        "User-Agent": "event-countdown-release-check",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    if extra:
        headers.update(extra)
    return headers


def _get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers=_headers())
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def _download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers=_headers())
    with urllib.request.urlopen(request, timeout=60) as response:
        destination.write_bytes(response.read())


def main() -> int:
    """Verify the latest release is usable by the Marketplace."""
    errors: list[str] = []
    try:
        release = _get_json(
            f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
        )
    except Exception as err:  # noqa: BLE001 - report any network/API error
        print(f"ERROR: could not read latest release: {err}", file=sys.stderr)
        return 1

    if release.get("draft") or release.get("prerelease"):
        errors.append("latest release must not be a draft or prerelease")

    assets = {asset["name"]: asset for asset in release.get("assets", [])}
    asset = assets.get(ASSET_NAME)
    if asset is None:
        errors.append(f"latest release has no {ASSET_NAME} asset")
    else:
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary) / ASSET_NAME
            try:
                _download(asset["browser_download_url"], archive)
            except Exception as err:  # noqa: BLE001 - report any download error
                errors.append(f"could not download {ASSET_NAME}: {err}")
            else:
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "tools" / "check_zip.py"),
                        str(archive),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if result.returncode != 0:
                    errors.append(
                        result.stderr.strip() or "release archive check failed"
                    )

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"Latest release OK: {release.get('tag_name')} ({ASSET_NAME})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

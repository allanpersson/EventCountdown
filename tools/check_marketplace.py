"""Check current and upcoming Marketplace/HACS requirements locally.

These checks complement the scheduled HACS Action and hassfest workflows. They
cover repository metadata that the Marketplace reads, the upcoming 2026.12
README exclusion markers, My Home Assistant links, brand image sizes and the
manifest key order required by hassfest.
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_FILE = ROOT / "custom_components" / "event_countdown" / "manifest.json"
HACS_FILE = ROOT / "hacs.json"
README_FILE = ROOT / "README.md"
BRAND_DIR = ROOT / "custom_components" / "event_countdown" / "brand"

EXCLUDE_START = "<!-- ha-marketplace:exclude-start -->"
EXCLUDE_END = "<!-- ha-marketplace:exclude-end -->"
ALLOWED_HACS_KEYS = {
    "name",
    "content_in_root",
    "zip_release",
    "filename",
    "hide_default_branch",
    "country",
    "homeassistant",
    "hacs",
    "persistent_directory",
    "render_readme",
}


def _read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def _png_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) from a PNG IHDR chunk."""
    data = path.read_bytes()[:24]
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def _excluded_lines(lines: list[str]) -> set[int]:
    """Return line indexes inside ha-marketplace exclusion markers."""
    excluded: set[int] = set()
    inside = False
    for index, line in enumerate(lines):
        if EXCLUDE_START in line:
            inside = True
            continue
        if EXCLUDE_END in line:
            inside = False
            continue
        if inside:
            excluded.add(index)
    return excluded


def _check_local_links(text: str, errors: list[str]) -> None:
    """Check that relative Markdown links point to files in the repository."""
    for match in re.finditer(r"\]\(([^)]+)\)", text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path = target.split("#", 1)[0]
        if path and not (ROOT / path).exists():
            errors.append(f"README.md: broken local link: {target}")


def main() -> int:
    """Validate Marketplace readiness metadata."""
    errors: list[str] = []
    manifest = _read_json(MANIFEST_FILE)
    hacs = _read_json(HACS_FILE)
    readme = README_FILE.read_text(encoding="utf-8")
    lines = readme.splitlines()

    # hassfest requires domain, name, then all other keys alphabetically.
    manifest_keys = list(manifest)
    if manifest_keys[:2] != ["domain", "name"]:
        errors.append("manifest.json: keys must start with 'domain', 'name'")
    elif manifest_keys[2:] != sorted(manifest_keys[2:]):
        errors.append("manifest.json: keys after 'name' must be alphabetical")

    categories = manifest.get("categories")
    if not isinstance(categories, list) or not 1 <= len(categories) <= 3:
        errors.append("manifest.json: 'categories' must contain 1 to 3 entries")
    elif len(set(categories)) != len(categories):
        errors.append("manifest.json: 'categories' must not contain duplicates")

    if "connectivity" in manifest:
        connectivity = manifest["connectivity"]
        if (
            not isinstance(connectivity, list)
            or not connectivity
            or len(set(connectivity)) != len(connectivity)
        ):
            errors.append(
                "manifest.json: 'connectivity' must be a non-empty list without duplicates"
            )

    for name, expected in (("icon.png", (256, 256)), ("icon@2x.png", (512, 512))):
        icon = BRAND_DIR / name
        if not icon.is_file():
            errors.append(f"brand/{name} is missing")
            continue
        size = _png_size(icon)
        if size != expected:
            errors.append(
                f"brand/{name} must be {expected[0]}x{expected[1]}, got {size}"
            )

    if "my.home-assistant.io/redirect/marketplace_repository/" not in readme and (
        "my.home-assistant.io/redirect/hacs_repository/" not in readme
    ):
        errors.append("README.md: missing My Home Assistant repository link")
    if "owner=allanpersson" not in readme:
        errors.append("README.md: My link must use owner=allanpersson")
    if "repository=hacs-EventCountdown" not in readme:
        errors.append("README.md: My link must use repository=hacs-EventCountdown")
    if "category=integration" not in readme:
        errors.append("README.md: My link must use category=integration")
    if re.search(r"^#{2,3}\s+Dansk\b", readme, re.MULTILINE):
        errors.append("README.md: documentation must be English-only")

    starts = sum(EXCLUDE_START in line for line in lines)
    ends = sum(EXCLUDE_END in line for line in lines)
    if starts == 0 or starts != ends:
        errors.append(
            "README.md: Marketplace exclusion markers are unbalanced "
            f"({starts} start, {ends} end)"
        )
    excluded = _excluded_lines(lines)
    for heading in ("## Installation", "### Installation"):
        index = next(
            (i for i, line in enumerate(lines) if line.strip() == heading), None
        )
        if index is not None and index not in excluded:
            errors.append(
                f"README.md: '{heading}' must be inside Marketplace exclusion markers"
            )

    unknown_hacs_keys = sorted(set(hacs) - ALLOWED_HACS_KEYS)
    if unknown_hacs_keys:
        errors.append(
            "hacs.json: unsupported keys: " + ", ".join(unknown_hacs_keys)
        )

    _check_local_links(readme, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("Marketplace readiness OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

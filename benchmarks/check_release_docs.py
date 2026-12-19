"""Check local Markdown links in the release-facing docs for missing targets."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


def slugify(value: str) -> str:
    value = re.sub(r"`([^`]*)`", r"\1", value).lower().strip()
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE)
    return re.sub(r"[\s-]+", "-", value).strip("-")


def anchors(path: Path) -> set[str]:
    result: set[str] = set()
    counts: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = HEADING.match(line)
        if not match:
            continue
        base = slugify(match.group(1))
        suffix = counts.get(base, 0)
        result.add(base if suffix == 0 else f"{base}-{suffix}")
        counts[base] = suffix + 1
    return result


def main() -> int:
    markdown = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
    problems: list[str] = []
    checked = 0
    anchor_cache: dict[Path, set[str]] = {}
    for source in markdown:
        contents = source.read_text(encoding="utf-8", errors="replace")
        for match in LINK.finditer(contents):
            raw = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parts = urlsplit(raw)
            if parts.scheme or raw.startswith("//"):
                continue
            checked += 1
            relative = unquote(parts.path)
            target = (source.parent / relative).resolve() if relative else source.resolve()
            if not target.exists():
                line = contents.count("\n", 0, match.start()) + 1
                problems.append(f"{source.relative_to(ROOT)}:{line}: missing {raw}")
                continue
            if parts.fragment and target.suffix.lower() in {".md", ".markdown"}:
                anchors_for_target = anchor_cache.setdefault(target, anchors(target))
                fragment = unquote(parts.fragment)
                if fragment not in anchors_for_target:
                    line = contents.count("\n", 0, match.start()) + 1
                    problems.append(f"{source.relative_to(ROOT)}:{line}: missing anchor {raw}")
    if problems:
        print("Broken local Markdown links:")
        print("\n".join(problems))
        return 1
    print(f"Markdown link check: {len(markdown)} files, {checked} local links, 0 broken")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""benchmarks/make_project_review_bundle.py — build the FULL-project review archive.

Walks the entire repository. Excludes build artifacts, VCS, virtualenvs, NTFS
Zone.Identifier markers, prior *.zip bundles, and (by default) source PDFs.
Writes PROJECT_REVIEW_README.md (already on disk) + fresh MANIFEST_SHA256.txt.
Run: python3 benchmarks/make_project_review_bundle.py [--with-pdfs]
"""
import hashlib, pathlib, sys, zipfile
from collections import Counter
ROOT = pathlib.Path(__file__).resolve().parents[1]
WITH_PDFS = "--with-pdfs" in sys.argv[1:]

EXCL_DIRS = {"__pycache__", ".git", ".venv", "venv", "env", ".pytest_cache",
             ".mypy_cache", ".ruff_cache", "node_modules", ".ipynb_checkpoints"}
EXCL_SUFFIX = {".pyc", ".pyo", ".zip", ".pyd", ".so"}
EXCL_NAME = {"MANIFEST_SHA256.txt"}          # regenerated fresh below
NAME_SUBSTR_EXCL = "Zone.Identifier"

def excluded(p: pathlib.Path) -> bool:
    rel = p.relative_to(ROOT)
    if any(part in EXCL_DIRS or part.endswith(".egg-info") for part in rel.parts): return True
    if NAME_SUBSTR_EXCL in p.name: return True
    if p.name in EXCL_NAME: return True
    suf = p.suffix.lower()
    if suf in EXCL_SUFFIX: return True
    if suf == ".pdf" and not WITH_PDFS: return True
    return False

files = [p for p in sorted(ROOT.rglob("*")) if p.is_file() and not excluded(p)]
readme = ROOT / "PROJECT_REVIEW_README.md"
if readme.is_file() and readme not in files: files.append(readme)
files = sorted(set(files))

man = "\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}"
                for p in files)
(ROOT / "MANIFEST_SHA256.txt").write_text(man + "\n", encoding="utf-8")
files.append(ROOT / "MANIFEST_SHA256.txt")

zp = ROOT / "nf_membrane_PROJECT_review.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        z.write(p, arcname="nf_membrane_PROJECT_review/" + p.relative_to(ROOT).as_posix())

print(f"PDFs included : {WITH_PDFS}")
print(f"files bundled : {len(files)}")
print(f"archive       : {zp.name}")
print(f"compressed    : {zp.stat().st_size/1024/1024:.2f} MiB")
print(f"uncompressed  : {sum(p.stat().st_size for p in files)/1024/1024:.2f} MiB")
print("\ntop-level groups:")
c = Counter(p.relative_to(ROOT).parts[0] for p in files)
for k, v in sorted(c.items()): print(f"  {k:30s} {v:4d} files")
ex = Counter()
for p in ROOT.rglob("*.pdf"):
    if excluded(p): ex["pdf(default-excluded)"] += 1
print(f"\nexcluded by rule: Zone.Identifier markers, __pycache__, *.pyc, prior *.zip"
      + ("" if WITH_PDFS else f", {ex.get('pdf(default-excluded)',0)} source PDFs"))
print("\nVerify integrity after transfer:")
print("  cd nf_membrane_PROJECT_review && sha256sum -c MANIFEST_SHA256.txt")

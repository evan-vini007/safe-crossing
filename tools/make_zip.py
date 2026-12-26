"""Make Safe_Crossing_Project.zip (project and README, without caches or temporary files)."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Safe_Crossing_Project.zip"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", ".vscode", ".idea", "video"}  # the video is uploaded on its own
SKIP_EXT = {".pyc", ".pyo", ".zip", ".tmp", ".log"}
# The team's final deck is docs/Safe_Crossing_Pitch_Final.*; the older generated deck is left out.
SKIP_FILES = {"Safe_Crossing_Pitch.pptx", "Safe_Crossing_Pitch.pdf"}


def main():
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if p.is_dir() or SKIP_DIRS & set(rel.parts) or p.suffix.lower() in SKIP_EXT or p.name.startswith("~$") or p.name in SKIP_FILES:
                continue
            z.write(p, Path("safe-crossing") / rel)
            n += 1
    print(f"Wrote {OUT} with {n} files, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

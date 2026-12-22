#!/usr/bin/env python3
"""
Smart file sorter / Умный сортировщик файлов.

  python sorter.py ~/Downloads                         # by type / по типам
  python sorter.py ~/Downloads --mode date             # Year/Month
  python sorter.py ~/Downloads --mode type_date --dry-run
  python sorter.py ~/Downloads --recursive --dest ~/Sorted
  python sorter.py ~/Downloads --undo
  python sorter.py ~/Downloads --lang en
"""
import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import i18n
from i18n import _

EXTS = {
    "cat.images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff", ".tif", ".heic", ".svg", ".raw", ".cr2", ".nef", ".arw", ".dng"},
    "cat.video": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".3gp"},
    "cat.music": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma", ".opus"},
    "cat.docs": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".epub", ".djvu", ".pages"},
    "cat.sheets": {".xls", ".xlsx", ".ods", ".csv", ".tsv", ".numbers"},
    "cat.slides": {".ppt", ".pptx", ".odp", ".key"},
    "cat.archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"},
    "cat.programs": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm", ".apk", ".appimage"},
    "cat.code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".sh", ".bat", ".ps1", ".java", ".c", ".cpp", ".cs", ".go", ".php", ".sql"},
}
UNDO_FILE = ".sorter_undo.json"


def category_of(path: Path) -> str:
    ext = path.suffix.lower()
    for key, exts in EXTS.items():
        if ext in exts:
            return _(key)
    return _("cat.other")


def file_date(path: Path) -> datetime:
    """EXIF date for photos (if Pillow is installed), otherwise modification time."""
    if path.suffix.lower() in {".jpg", ".jpeg", ".tiff", ".tif", ".heic"}:
        try:
            from PIL import Image
            with Image.open(path) as img:
                exif = img.getexif()
                raw = exif.get_ifd(0x8769).get(36867) or exif.get(306)
                if raw:
                    return datetime.strptime(str(raw)[:19], "%Y:%m:%d %H:%M:%S")
        except Exception:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime)


def target_dir(path: Path, dest: Path, mode: str) -> Path:
    if mode == "type":
        return dest / category_of(path)
    d = file_date(path)
    date_part = Path(str(d.year)) / f"{d.month:02}_{i18n.months()[d.month - 1]}"
    if mode == "date":
        return dest / date_part
    return dest / category_of(path) / date_part


def unique_path(p: Path) -> Path:
    i, out = 1, p
    while out.exists():
        out = p.with_name(f"{p.stem} ({i}){p.suffix}")
        i += 1
    return out


def collect(source: Path, recursive: bool, dest: Path):
    managed = {_(k) for k in EXTS} | {_("cat.other")}
    it = source.rglob("*") if recursive else source.iterdir()
    for p in it:
        if not p.is_file() or p.name.startswith("."):
            continue
        rel = p.relative_to(source)
        # skip files that are already inside our own folders
        if dest == source and len(rel.parts) > 1 and (rel.parts[0] in managed or rel.parts[0].isdigit()):
            continue
        if dest != source and dest in p.parents:
            continue
        yield p


def sort_files(source: Path, dest: Path, mode: str, recursive: bool, dry_run: bool):
    moves, stats = [], {}
    for f in list(collect(source, recursive, dest)):
        tdir = target_dir(f, dest, mode)
        if f.parent == tdir:
            continue
        target = unique_path(tdir / f.name)
        k = tdir.relative_to(dest).as_posix()
        stats[k] = stats.get(k, 0) + 1
        if dry_run:
            print(_("sorter.dry_line", src=f.relative_to(source), dst=target.relative_to(dest)))
            continue
        tdir.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(target))
        moves.append({"from": str(f), "to": str(target)})

    if moves:
        log = {"time": datetime.now().isoformat(timespec="seconds"), "moves": moves}
        (source / UNDO_FILE).write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
        if recursive:
            remove_empty_dirs(source, keep=dest)

    print()
    print(_("sorter.will_move" if dry_run else "sorter.moved", n=sum(stats.values())))
    for k in sorted(stats):
        print(f"  {k}: {stats[k]}")
    if moves:
        print("\n" + _("sorter.undo_hint", cmd=f'python sorter.py "{source}" --undo'))


def remove_empty_dirs(root: Path, keep: Path):
    for d in sorted((p for p in root.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if d != keep and not any(d.iterdir()):
            d.rmdir()


def undo(source: Path):
    log_path = source / UNDO_FILE
    if not log_path.exists():
        sys.exit(_("sorter.no_undo"))
    log = json.loads(log_path.read_text(encoding="utf-8"))
    restored = 0
    for m in reversed(log["moves"]):
        src, dst = Path(m["to"]), Path(m["from"])
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(unique_path(dst)))
            restored += 1
            for parent in list(src.parents)[:3]:  # remove emptied category folders
                try:
                    parent.rmdir()
                except OSError:
                    break
    log_path.unlink()
    print(_("sorter.restored", n=restored, time=log["time"]))


def main():
    ap = argparse.ArgumentParser(description=_("sorter.desc"))
    ap.add_argument("source", help=_("sorter.h_source"))
    ap.add_argument("--mode", choices=["type", "date", "type_date"], default="type", help=_("sorter.h_mode"))
    ap.add_argument("--dest", help=_("sorter.h_dest"))
    ap.add_argument("--recursive", action="store_true", help=_("sorter.h_recursive"))
    ap.add_argument("--dry-run", action="store_true", help=_("sorter.h_dry"))
    ap.add_argument("--undo", action="store_true", help=_("sorter.h_undo"))
    i18n.add_lang_arg(ap)
    a = ap.parse_args()

    source = Path(a.source).expanduser().resolve()
    if not source.is_dir():
        sys.exit(_("common.no_folder", path=source))
    if a.undo:
        return undo(source)
    dest = Path(a.dest).expanduser().resolve() if a.dest else source
    sort_files(source, dest, a.mode, a.recursive, a.dry_run)


if __name__ == "__main__":
    i18n.setup()
    main()

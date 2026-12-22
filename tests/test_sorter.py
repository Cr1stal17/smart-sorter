import os
import time
from datetime import datetime
from pathlib import Path

import i18n
import sorter

FILES = {"photo.jpg": "x", "doc.pdf": "x", "table.xlsx": "x", "song.mp3": "x", "a.zip": "x",
         "run.py": "x", "strange.xyz": "x", "Отчёт.docx": "x"}


def tree(folder):
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and not p.name.startswith("."))


def test_category_by_extension():
    assert sorter.category_of(Path("x.JPG")) == "Images"
    assert sorter.category_of(Path("x.pdf")) == "Documents"
    assert sorter.category_of(Path("x.unknown")) == "Other"
    i18n.set_lang("ru")
    assert sorter.category_of(Path("x.mp4")) == "Видео"


def test_sort_by_type(tmp_path, make_files):
    make_files(tmp_path, FILES)
    sorter.sort_files(tmp_path, tmp_path, "type", False, False)
    assert tree(tmp_path) == sorted(["Archives/a.zip", "Code/run.py", "Documents/doc.pdf", "Documents/Отчёт.docx",
                                     "Images/photo.jpg", "Music/song.mp3", "Other/strange.xyz", "Spreadsheets/table.xlsx"])


def test_preview_moves_nothing(tmp_path, make_files, capsys):
    make_files(tmp_path, FILES)
    sorter.sort_files(tmp_path, tmp_path, "type", False, True)
    assert tree(tmp_path) == sorted(FILES)
    assert "[preview]" in capsys.readouterr().out


def test_sort_by_date_uses_modification_time(tmp_path, make_files):
    make_files(tmp_path, {"old.txt": "x"})
    ts = time.mktime(datetime(2023, 3, 15, 12, 0).timetuple())
    os.utime(tmp_path / "old.txt", (ts, ts))
    sorter.sort_files(tmp_path, tmp_path, "date", False, False)
    assert tree(tmp_path) == ["2023/03_March/old.txt"]


def test_type_and_date(tmp_path, make_files):
    make_files(tmp_path, {"a.pdf": "x"})
    ts = time.mktime(datetime(2025, 12, 1).timetuple())
    os.utime(tmp_path / "a.pdf", (ts, ts))
    sorter.sort_files(tmp_path, tmp_path, "type_date", False, False)
    assert tree(tmp_path) == ["Documents/2025/12_December/a.pdf"]


def test_existing_files_are_never_overwritten(tmp_path, make_files):
    make_files(tmp_path, {"Images/pic.png": "old", "pic.png": "new"})
    sorter.sort_files(tmp_path, tmp_path, "type", False, False)
    assert (tmp_path / "Images/pic.png").read_text() == "old"
    assert (tmp_path / "Images/pic (1).png").read_text() == "new"


def test_undo_restores_everything(tmp_path, make_files):
    make_files(tmp_path, FILES)
    sorter.sort_files(tmp_path, tmp_path, "type", False, False)
    sorter.undo(tmp_path)
    assert tree(tmp_path) == sorted(FILES)
    assert not any(p.is_dir() for p in tmp_path.iterdir())  # empty category folders removed


def test_recursive_into_other_destination(tmp_path, make_files):
    src, dst = tmp_path / "src", tmp_path / "dst"
    make_files(src, {"deep/inner/a.jpg": "x", "b.txt": "x"})
    sorter.sort_files(src, dst, "type", True, False)
    assert tree(dst) == ["Documents/b.txt", "Images/a.jpg"]
    assert tree(src) == []


def test_already_sorted_files_stay(tmp_path, make_files):
    make_files(tmp_path, {"Images/a.jpg": "x"})
    sorter.sort_files(tmp_path, tmp_path, "type", True, False)
    assert tree(tmp_path) == ["Images/a.jpg"]

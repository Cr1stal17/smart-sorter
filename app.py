#!/usr/bin/env python3
"""SmartSorter — window app. Command-line version: sorter.py"""
from pathlib import Path

import sorter
from gui_common import ToolPage, run_app
from i18n import _

UPDATE_REPO = "Cr1stal17/smart-sorter"  # where new versions are published (GitHub Releases)
APP_NAME, VERSION = "SmartSorter", "1.6.0"


class SorterPage(ToolPage):
    nav_key = "nav_sorter"

    def build(self):
        self.src = self.path_row(_("gui.folder_source"))
        self.dest = self.path_row(_("gui.folder_dest_opt"))
        self.mode = self.options_row(_("gui.mode"), {"type": _("gui.mode_type"), "date": _("gui.mode_date"),
                                                     "type_date": _("gui.mode_type_date")}, "type")
        (self.rec,) = self.checks_row([(_("gui.recursive"), False)])
        self.hint_row(_("gui.sorter_hint"))
        self.button(_("gui.preview"), lambda: self.go(True))
        self.button(_("gui.run_sort"), lambda: self.go(False))
        self.button(_("gui.undo"), self.undo, color="secondary")
        last = self.app.db.get("last_folder")
        if last:
            self.src.set(last)

    def go(self, dry):
        if not self.need_dir(self.src.get()):
            return
        src = Path(self.src.get()).expanduser().resolve()
        dest = Path(self.dest.get()).expanduser().resolve() if self.dest.get().strip() else src
        self.app.db.set("last_folder", str(src))
        mode, rec = self.mode(), self.rec.get()
        self.run(lambda: sorter.sort_files(src, dest, mode, rec, dry), _("gui.preview") if dry else _("gui.run_sort"))

    def undo(self):
        if self.need_dir(self.src.get()):
            src = Path(self.src.get()).expanduser().resolve()
            self.run(lambda: sorter.undo(src), _("gui.undo"))


KW = dict(app_name=APP_NAME, version=VERSION, update_repo=UPDATE_REPO, accent=("#2bb673", "#23995f", "#ffffff"), pages=[("sorter", SorterPage, "🗂")], size="1000x720")


if __name__ == "__main__":
    run_app(**KW)

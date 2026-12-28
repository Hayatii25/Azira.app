"""
EXPORT: semua tugas pengguna ke Excel (.xlsx) atau CSV.
Kolomnya dibuat mudah dibaca (bahasa Indonesia), bukan kolom mentah dari sheet.
"""
from __future__ import annotations

import csv
import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from lib import rules
from lib.rules import EFFORT_LABEL, Task

HEADERS = ["No", "Tugas", "Kategori", "Mata kuliah", "Deadline", "Ukuran", "Status", "Dibuat", "Selesai pada"]
WIDTHS = [5, 40, 16, 22, 18, 10, 15, 18, 18]
DATE_COLS = {"Deadline", "Dibuat", "Selesai pada"}


def _status(t: Task) -> str:
    if t.done:
        return "Selesai"
    return "Terlambat" if t.due and t.due < rules.now() else "Belum selesai"


def _ordered(tasks: list[Task]) -> list[Task]:
    """Belum selesai dulu (deadline terdekat), lalu yang selesai (terbaru)."""
    pend = sorted((t for t in tasks if not t.done), key=rules.by_due)
    done = sorted((t for t in tasks if t.done),
                  key=lambda t: t.completed_at.timestamp() if t.completed_at else 0, reverse=True)
    return pend + done


def _safe(text: str) -> str:
    """Teks yang diawali = + - @ dianggap rumus oleh Excel. Tambah ' supaya tetap jadi teks biasa."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def _rows(tasks: list[Task]) -> list[list]:
    """Satu baris per tugas. Tanggal tetap berupa datetime (tanpa zona waktu, sudah WIB)."""
    plain = lambda d: d.replace(tzinfo=None) if d else None  # noqa: E731
    return [[i, _safe(t.name), t.category, _safe(t.course), plain(t.due), EFFORT_LABEL.get(t.effort, t.effort),
             _status(t), plain(t.created_at), plain(t.completed_at)]
            for i, t in enumerate(_ordered(tasks), start=1)]


def to_csv(tasks: list[Task]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(HEADERS)
    for row in _rows(tasks):
        w.writerow([v.strftime("%Y-%m-%d %H:%M") if hasattr(v, "strftime") else v for v in row])
    return buf.getvalue().encode("utf-8-sig")  # BOM: supaya Excel membaca huruf/emoji dengan benar


def to_excel(tasks: list[Task]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Tugas AZIRA"
    ws.append(HEADERS)
    for row in _rows(tasks):
        ws.append(row)

    head = Font(name="Arial", bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor="4F46E5")
    for c in ws[1]:
        c.font, c.fill, c.alignment = head, fill, Alignment(vertical="center")
    body = Font(name="Arial")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = body
            if HEADERS[c.column - 1] in DATE_COLS:
                c.number_format = "dd mmm yyyy hh:mm"
    for i, w in enumerate(WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

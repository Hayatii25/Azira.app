"""
IMPORT: baca tugas dari file Excel (.xlsx) atau CSV.
Formatnya sama dengan hasil Export, jadi alurnya: Export -> ubah di Excel -> Import.
Kolom wajib hanya "Tugas"; kolom lain boleh kosong atau tidak ada.
"""
from __future__ import annotations

import csv
import io
from datetime import datetime

from openpyxl import load_workbook

from lib import rules
from lib.export import HEADERS
from lib.rules import EFFORT_LABEL, Task

MAX_BYTES = 1_000_000  # 1 MB sudah lebih dari cukup untuk ribuan tugas
MAX_ROWS = 300

# Nama kolom yang diterima (huruf besar/kecil tidak masalah)
ALIASES = {
    "tugas": "Tugas", "task": "Tugas", "nama tugas": "Tugas",
    "kategori": "Kategori", "category": "Kategori",
    "mata kuliah": "Mata kuliah", "course": "Mata kuliah", "matkul": "Mata kuliah",
    "deadline": "Deadline", "due dates": "Deadline", "due date": "Deadline", "tenggat": "Deadline",
    "ukuran": "Ukuran", "effort": "Ukuran",
    "status": "Status",
    "selesai pada": "Selesai pada", "completed at": "Selesai pada",
}
EFFORT_FROM = {**{v: k for k, v in EFFORT_LABEL.items()}, **{k: k for k in EFFORT_LABEL}}


class FileProblem(Exception):
    """Masalah dengan file secara keseluruhan (bukan per baris)."""


def _read_table(name: str, data: bytes) -> list[list]:
    if len(data) > MAX_BYTES:
        raise FileProblem("File terlalu besar (maksimal 1 MB).")
    if name.lower().endswith(".csv"):
        text = data.decode("utf-8-sig", errors="replace")
        dialect = csv.Sniffer().sniff(text[:2000], delimiters=",;\t") if text.strip() else csv.excel
        return [row for row in csv.reader(io.StringIO(text), dialect)]
    if name.lower().endswith(".xlsx"):
        try:
            wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        except Exception as e:  # noqa: BLE001
            raise FileProblem("File Excel tidak bisa dibuka. Pastikan formatnya .xlsx.") from e
        return [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    raise FileProblem("Format file harus .xlsx atau .csv.")


def _text(v) -> str:
    return "" if v is None else str(v).strip()


def _date(v) -> datetime | None:
    if isinstance(v, datetime):
        return v.replace(tzinfo=rules.TZ) if v.tzinfo is None else v
    return rules.parse_date(_text(v))


def read(name: str, data: bytes, existing: list[Task]) -> list[dict]:
    """Ubah file menjadi daftar baris pratinjau:
    {"Tugas", "Kategori", "Mata kuliah", "Deadline", "Ukuran", "Status", "Catatan", "ok", "due", "done_at"}"""
    table = [r for r in _read_table(name, data) if any(_text(c) for c in r)]
    if not table:
        raise FileProblem("File kosong.")
    cols = {i: ALIASES.get(_text(h).lower()) for i, h in enumerate(table[0])}
    if "Tugas" not in cols.values():
        raise FileProblem('Kolom "Tugas" tidak ditemukan di baris pertama. Pakai template atau hasil Export.')
    body = table[1:]
    if len(body) > MAX_ROWS:
        raise FileProblem(f"Terlalu banyak baris (maksimal {MAX_ROWS}).")

    seen = {(t.name.strip().lower(), rules.to_sheet(t.due) if t.due else "") for t in existing}
    out = []
    for raw in body:
        v = {col: raw[i] if i < len(raw) else None for i, col in cols.items() if col}
        if not any(_text(x) for x in v.values()):  # baris tanpa isi di kolom yang dikenal (mis. petunjuk)
            continue
        notes: list[str] = []
        name_ = _text(v.get("Tugas"))[:200]
        if name_[:2] in ("'=", "'+", "'-", "'@"):  # tanda pengaman dari Export
            name_ = name_[1:]
        due = _date(v.get("Deadline"))
        if _text(v.get("Deadline")) and not due:
            notes.append("deadline tidak terbaca → tanpa deadline")
        cat = rules.to_category(v.get("Kategori"), _text(v.get("Mata kuliah")))
        if _text(v.get("Kategori")) and cat == "Lainnya" and _text(v.get("Kategori")).lower() != "lainnya":
            notes.append("kategori tidak dikenal → Lainnya")
        effort = EFFORT_FROM.get(_text(v.get("Ukuran")).lower(), "medium")
        if _text(v.get("Ukuran")) and _text(v.get("Ukuran")).lower() not in EFFORT_FROM:
            notes.append("ukuran tidak dikenal → sedang")
        done = _text(v.get("Status")).lower() in ("selesai", "completed", "done")
        done_at = (_date(v.get("Selesai pada")) or rules.now()) if done else None

        key = (name_.lower(), rules.to_sheet(due) if due else "")
        ok = bool(name_)
        if not name_:
            notes = ["nama tugas kosong → dilewati"]
        elif name_.lower().startswith("contoh:"):
            ok, notes = False, ["baris contoh → dilewati"]
        elif key in seen:
            ok, notes = False, ["sudah ada → dilewati"]
        seen.add(key)
        out.append({"Tugas": name_, "Kategori": cat, "Mata kuliah": _text(v.get("Mata kuliah"))[:100],
                    "Deadline": rules.fmt_dt(due), "Ukuran": EFFORT_LABEL[effort],
                    "Status": "Selesai" if done else "Belum selesai", "Catatan": "; ".join(notes) or "✓",
                    "ok": ok, "due": due, "effort": effort, "done_at": done_at})
    return out


def template() -> bytes:
    """File Excel kosong dengan kolom yang benar + satu contoh baris."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Tugas AZIRA"
    cols = HEADERS[1:7]  # Tugas ... Status
    ws.append(cols)
    ws.append(["Contoh: Laporan praktikum Basis Data", "Kuliah", "Basis Data", "2027-01-08 23:59", "sedang",
               "Belum selesai"])
    for c in ws[1]:
        c.font, c.fill = Font(name="Arial", bold=True, color="FFFFFF"), PatternFill("solid", fgColor="4F46E5")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial", italic=True, color="64748B")
    for col, w in zip("ABCDEF", [40, 16, 22, 18, 10, 15]):
        ws.column_dimensions[col].width = w
    ws["H1"] = "Petunjuk"
    ws["H1"].font = Font(name="Arial", bold=True)
    tips = ["Hapus baris contoh, lalu isi satu tugas per baris.", "Hanya kolom Tugas yang wajib.",
            "Kategori: Kuliah, Proyek Pribadi, Harian, Organisasi, Lainnya.",
            "Deadline: yyyy-mm-dd HH:MM (misalnya 2027-01-08 23:59). Tanpa jam = 23:59.",
            "Ukuran: kecil, sedang, atau besar.", "Status: Belum selesai atau Selesai."]
    for i, t in enumerate(tips, start=2):
        ws[f"H{i}"] = t
        ws[f"H{i}"].font = Font(name="Arial")
    ws.column_dimensions["H"].width = 70
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

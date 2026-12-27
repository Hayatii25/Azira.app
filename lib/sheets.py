"""
Baca & tulis data tugas.

Ada 2 "backend" dengan fungsi yang sama:
- GoogleSheet: sheet asli yang juga dipakai bot Telegram (butuh secrets).
- LocalCSV:    file data/demo_tasks.csv, untuk latihan tanpa Google (mode demo).

Halaman cukup memanggil: load_rows(), add_tasks(), update_task().
"""
from __future__ import annotations

import csv
from pathlib import Path

import streamlit as st

from lib.rules import COLUMNS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEMO_FILE = DATA_DIR / "demo_tasks.csv"            # dipakai & diubah saat mode demo (tidak di-commit)
DEMO_ORIGINAL = DATA_DIR / "demo_tasks_original.csv"  # salinan asli; hapus demo_tasks.csv untuk reset


def _has_google() -> bool:
    try:
        return "gcp_service_account" in st.secrets and "sheet" in st.secrets
    except Exception:  # belum ada file secrets.toml
        return False


def mode() -> str:
    return "google" if _has_google() else "demo"


# ---------- Google Sheets ----------
@st.cache_resource
def _worksheet():
    import gspread
    client = gspread.service_account_from_dict(dict(st.secrets["gcp_service_account"]))
    sh = client.open_by_key(st.secrets["sheet"]["id"])
    return sh.worksheet(st.secrets["sheet"].get("tab", "Tasks"))


def _google_rows() -> list[dict]:
    values = _worksheet().get_all_values()  # semua sebagai teks
    if not values:
        return []
    header = values[0]
    return [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in values[1:]]


# ---------- CSV lokal (mode demo) ----------
def _csv_rows() -> list[dict]:
    if not DEMO_FILE.exists() and DEMO_ORIGINAL.exists():
        DEMO_FILE.write_bytes(DEMO_ORIGINAL.read_bytes())
    if not DEMO_FILE.exists():
        return []
    with DEMO_FILE.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _csv_write(rows: list[dict]) -> None:
    with DEMO_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})


# ---------- Fungsi yang dipakai halaman ----------
@st.cache_data(ttl=20, show_spinner=False)
def load_rows() -> list[dict]:
    """Semua baris di sheet (disimpan sebentar supaya tidak lambat)."""
    return _google_rows() if mode() == "google" else _csv_rows()


def add_tasks(new_rows: list[dict]) -> None:
    """Tambah satu atau beberapa tugas sekaligus."""
    if mode() == "google":
        ws = _worksheet()
        header = ws.row_values(1)
        ws.append_rows([[r.get(c, "") for c in header] for r in new_rows], value_input_option="RAW")
    else:
        _csv_write(_csv_rows() + new_rows)
    load_rows.clear()


def update_task(task_id: str, changes: dict) -> None:
    """Ubah kolom tertentu dari satu tugas, dicari berdasarkan Task ID."""
    if mode() == "google":
        ws = _worksheet()
        header = ws.row_values(1)
        ids = ws.col_values(header.index("Task ID") + 1)
        row = ids.index(task_id) + 1  # error kalau tidak ketemu
        cells = []
        import gspread
        for col, value in changes.items():
            cells.append(gspread.Cell(row, header.index(col) + 1, value))
        ws.update_cells(cells, value_input_option="RAW")
    else:
        rows = _csv_rows()
        for r in rows:
            if r.get("Task ID") == task_id:
                r.update(changes)
        _csv_write(rows)
    load_rows.clear()

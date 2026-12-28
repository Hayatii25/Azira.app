"""
Potongan tampilan yang dipakai di banyak halaman:
kartu tugas, tombol selesai, dan pesan apresiasi.
"""
from __future__ import annotations

import re
from html import escape

import streamlit as st

from lib import rules, sheets
from lib.rules import CAT_EMOJI, EFFORT_LABEL, Task


# Warna titik deadline (sama di semua halaman)
COLORS = {"🔴": "#ef4444", "🟠": "#f59e0b", "🟡": "#facc15", "🟢": "#22c55e", "📌": "#94a3b8"}
LEGEND = [("🔴", "Lewat deadline"), ("🟠", "&lt; 24 jam"), ("🟡", "&lt; 3 hari"),
          ("🟢", "Santai"), ("📌", "Tanpa deadline")]

CARD = "background:#fff;border:1px solid #e3e8f2;box-shadow:0 4px 14px #0f172a0a;"
STYLE = """<style>
/* Font teks tanpa "Source Sans" bawaan Streamlit: font itu punya emoji hitam-putih kecil (🤖 rusak) */
.stApp :is(p, li, label, h1, h2, h3, h4, h5, h6, input, textarea, button, .az,
  [data-testid="stMetricValue"], [data-baseweb="select"] div) {
  font-family: "Plus Jakarta Sans", system-ui, sans-serif;
}
/* Kartu tugas */
[class*="st-key-card_"] {CARD border-radius:14px;padding:12px 16px}
[class*="st-key-card_red"] {border-left:3px solid #e11d48}
.dot {display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:10px}
.sub {color:#8390a6;font-size:13px;margin-left:21px}
.sub .late {color:#e11d48;font-weight:600}
[class*="st-key-done_"] button {background:#ecfdf5;border:1.5px solid #86efac;color:#16a34a}
.legend span.item {margin-right:18px;white-space:nowrap}
/* Ikon 🔗 di samping judul tidak perlu */
[data-testid="stHeaderActionElements"] {display:none}
/* Angka statistik: Selesai hijau, Terlambat merah (sama seperti Beranda) */
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetricValue"] {color:#16a34a}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetricValue"] {color:#e11d48}
</style>""".replace("CARD", CARD)


def apply_style() -> None:
    """Gaya bersama untuk semua halaman (dipanggil sekali di app.py)."""
    st.html(STYLE)


def legend(inline: bool = False) -> None:
    """Keterangan warna titik deadline."""
    sep = '<span class="item">' if inline else "<div>"
    end = "</span>" if inline else "</div>"
    st.html('<div class="az legend">' + "".join(
        f'{sep}<span class="dot" style="background:{COLORS[k]}"></span>{v}{end}' for k, v in LEGEND) + "</div>")


def chat_id() -> str:
    return st.session_state.get("chat_id", "")


def my_tasks() -> list[Task]:
    """Semua tugas milik pengguna yang sedang login."""
    return rules.tasks_for(sheets.load_rows(), chat_id())


def mark_done(task: Task, tasks: list[Task]) -> None:
    """Tandai selesai + siapkan pesan apresiasi (ditampilkan setelah halaman dimuat ulang)."""
    st.session_state["reward"] = rules.reward(task, tasks)
    try:
        sheets.update_task(task.id, {"Status": "Completed", "Completed At": rules.to_sheet(rules.now())})
    except Exception as e:  # noqa: BLE001
        st.session_state.pop("reward", None)
        st.session_state["error"] = f"⚠️ Gagal menyimpan, coba lagi sebentar. ({e})"


def show_messages() -> None:
    """Tampilkan apresiasi / error dari aksi sebelumnya (panggil di atas setiap halaman)."""
    if err := st.session_state.pop("error", None):
        st.error(err)
    if r := st.session_state.pop("reward", None):
        st.success(r["title"] + "\n\n" + "  \n".join(r["lines"]))
        st.toast("Tugas selesai! 🎉")
        if r["all_planned_done"]:
            st.balloons()


def task_card(t: Task, tasks: list[Task], key: str) -> None:
    """Satu tugas dalam kartu, dengan tombol ✓ (tandai selesai) di kanan. Dipakai di Beranda dan Tugas Saya."""
    key = re.sub(r"[^A-Za-z0-9-]", "-", key)
    color = "red" if (t.flag == "🔴" and not t.done) else "ok"
    with st.container(key=f"card_{color}_{key}_{t.id}"):
        info, action = st.columns([9, 1], vertical_alignment="center")
        if t.done:
            when = f"Selesai {rules.fmt_dt(t.completed_at)}" if t.completed_at else "Selesai"
            info.html(f'<div class="az"><span class="dot" style="background:#cbd5e1"></span>'
                      f'<s>{CAT_EMOJI[t.category]} {escape(t.name)}</s>'
                      f'<div class="sub">✅ {escape(when)}</div></div>')
            return
        late = t.due is not None and t.due < rules.now()
        due = f'<span class="late">⚠️ {escape(rules.fmt_due(t.due))}</span>' if late else f"📅 {escape(rules.fmt_due(t.due))}"
        extra = [t.course, f"ukuran {EFFORT_LABEL.get(t.effort, t.effort)}" if t.effort else ""]
        extra = "".join(f" · {escape(m)}" for m in extra if m)
        info.html(f'<div class="az"><span class="dot" style="background:{COLORS[t.flag]}"></span>'
                  f'<b>{CAT_EMOJI[t.category]} {escape(t.name)}</b>'
                  f'<div class="sub">{due}{extra}</div></div>')
        action.button("✓", key=f"done_{key}_{t.id}", help="Tandai selesai",
                      on_click=mark_done, args=(t, tasks))

def new_row(name: str, due: str, category: str, course: str, effort: str) -> dict:
    """Baris baru untuk sheet, dengan kolom yang sama seperti bot Telegram."""
    return {
        "Task ID": rules.new_task_id(), "Task": name.strip(), "Chat ID": chat_id(), "Status": "Pending",
        "Created At": rules.to_sheet(rules.now()), "Due Dates": due, "Category": category,
        "Course": course.strip(), "Effort": effort, "Completed At": "", "Planned On": "", "Reminded": "",
    }

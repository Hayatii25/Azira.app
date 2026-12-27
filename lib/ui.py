"""
Potongan tampilan yang dipakai di banyak halaman:
kartu tugas, tombol selesai, dan pesan apresiasi.
"""
from __future__ import annotations

import streamlit as st

from lib import rules, sheets
from lib.rules import CAT_EMOJI, EFFORT_LABEL, Task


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
    """Satu tugas dalam kotak, dengan tombol ✅ di kanan."""
    with st.container(border=True):
        left, right = st.columns([6, 1], vertical_alignment="center")
        with left:
            if t.done:
                st.markdown(f"✅ ~~{t.name}~~")
                st.caption(f"Selesai {rules.fmt_dt(t.completed_at)}" if t.completed_at else "Selesai")
            else:
                st.markdown(f"{t.flag} {CAT_EMOJI[t.category]} **{t.name}**")
                meta = [f"📅 {rules.fmt_dt(t.due)}"]
                if t.course:
                    meta.append(t.course)
                if t.effort:
                    meta.append(f"ukuran {EFFORT_LABEL.get(t.effort, t.effort)}")
                st.caption(" · ".join(meta))
        with right:
            if not t.done:
                st.button("✅", key=f"{key}-{t.id}", help="Tandai selesai",
                          on_click=mark_done, args=(t, tasks))


def new_row(name: str, due: str, category: str, course: str, effort: str) -> dict:
    """Baris baru untuk sheet, dengan kolom yang sama seperti bot Telegram."""
    return {
        "Task ID": rules.new_task_id(), "Task": name.strip(), "Chat ID": chat_id(), "Status": "Pending",
        "Created At": rules.to_sheet(rules.now()), "Due Dates": due, "Category": category,
        "Course": course.strip(), "Effort": effort, "Completed At": "", "Planned On": "", "Reminded": "",
    }

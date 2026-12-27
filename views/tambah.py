"""
TAMBAH TUGAS
Dua cara: tulis seperti chat (dibaca AI lewat n8n), atau isi formulir biasa.
"""
from datetime import datetime, time

import streamlit as st

from lib import n8n, rules, sheets, ui
from lib.rules import CAT_EMOJI, EFFORT_LABEL, EFFORTS

st.title("➕ Tambah Tugas")
CAT_CHOICES = ["Kuliah", "Proyek Pribadi", "Harian", "Organisasi"]
GUESS_LABEL = {"time": "jam", "date": "tanggal", "category": "kategori", "effort": "ukuran", "course": "mata kuliah"}


def save(rows: list[dict]) -> None:
    try:
        sheets.add_tasks(rows)
    except Exception as e:  # noqa: BLE001
        st.error(f"⚠️ Gagal menyimpan, coba lagi sebentar. ({e})")
        return
    st.toast(f"{len(rows)} tugas tersimpan ✅")
    for r in rows:
        st.success(f"✅ **Tugas dicatat**  \n📝 {r['Task']}  \n"
                   f"📅 {rules.fmt_dt(rules.parse_date(r['Due Dates']))}  \n"
                   f"🏷️ {CAT_EMOJI[r['Category']]} {r['Category']}"
                   f"{' · ' + r['Course'] if r['Course'] else ''} · ukuran {EFFORT_LABEL.get(r['Effort'], r['Effort'])}")


chat_tab, form_tab = st.tabs(["💬 Tulis seperti chat", "📝 Isi formulir"])

# ---------- 1. Tulis seperti chat (AI) ----------
with chat_tab:
    st.caption("Contoh: *Catat tugas basdat jumat jam 8 malam, tugas besar* — "
               "atau beberapa sekaligus: *kuis jarkom senin, beli galon besok*")
    text = st.text_area("Tulis tugasmu", key="chat_text", height=90)
    clicked = st.button("🤖 Baca dengan AI", type="primary")
    if clicked and not text.strip():
        st.warning("Tulis tugasnya dulu ya.")
    elif clicked:
        with st.spinner("AZIRA sedang membaca…"):
            result = n8n.parse_tasks(text, ui.chat_id())
        if "error" in result:
            st.error(result["error"] + " Kamu tetap bisa memakai tab **Isi formulir**.")
        elif result["question"] and not result["tasks"]:
            st.info(f"🤔 {result['question']}")
        else:
            st.session_state["draft"] = [{
                "Tugas": t.get("task", ""),
                "Deadline": t.get("due_date", ""),
                "Kategori": rules.to_category(t.get("category")) if rules.to_category(t.get("category")) in CAT_CHOICES else "Kuliah",
                "Mata kuliah": t.get("course", ""),
                "Ukuran": t.get("effort", "medium") if t.get("effort") in EFFORTS else "medium",
                "Ditebak": ", ".join(GUESS_LABEL.get(g, g) for g in (t.get("guessed", []) or [])),
            } for t in result["tasks"]]

    if draft := st.session_state.get("draft"):
        st.write("**Cek dulu sebelum disimpan.** Kamu bisa mengubah isi tabel ini.")
        edited = st.data_editor(
            draft, key="draft_editor", width="stretch", num_rows="dynamic",
            column_config={
                "Deadline": st.column_config.TextColumn(help="Format: yyyy-mm-dd HH:MM, kosongkan jika tidak ada"),
                "Kategori": st.column_config.SelectboxColumn(options=CAT_CHOICES, required=True),
                "Ukuran": st.column_config.SelectboxColumn(options=EFFORTS, required=True),
                "Ditebak": st.column_config.TextColumn(disabled=True, help="Bagian yang ditebak AI, cek lagi ya"),
            })
        c1, c2 = st.columns(2)
        if c1.button("💾 Simpan semua", type="primary", width="stretch"):
            rows, bad = [], []
            for d in edited:
                if not str(d.get("Tugas", "")).strip():
                    continue
                due = str(d.get("Deadline") or "").strip()
                if due and not rules.parse_date(due):
                    bad.append(d["Tugas"])
                rows.append(ui.new_row(d["Tugas"], due, d["Kategori"], str(d.get("Mata kuliah") or ""), d["Ukuran"]))
            if bad:
                st.error("Format deadline salah untuk: " + ", ".join(bad) + ". Pakai yyyy-mm-dd HH:MM.")
            elif rows:
                save(rows)
                st.session_state.pop("draft", None)
        if c2.button("Batal", width="stretch"):
            st.session_state.pop("draft", None)
            st.rerun()

# ---------- 2. Formulir biasa ----------
with form_tab:
    with st.form("manual", clear_on_submit=True):
        name = st.text_input("Nama tugas *")
        no_deadline = st.checkbox("Tanpa deadline")
        c1, c2 = st.columns(2)
        d = c1.date_input("Tanggal deadline", value=rules.now().date(), format="DD/MM/YYYY")
        tm = c2.time_input("Jam", value=time(23, 59))
        c3, c4 = st.columns(2)
        cat = c3.selectbox("Kategori", CAT_CHOICES)
        effort = c4.radio("Ukuran tugas", EFFORTS, index=1, horizontal=True,
                          format_func=lambda e: EFFORT_LABEL[e])
        course = st.text_input("Mata kuliah (khusus kategori Kuliah)")
        if st.form_submit_button("💾 Simpan", type="primary"):
            if not name.strip():
                st.error("Nama tugas wajib diisi.")
            else:
                due = "" if no_deadline else rules.to_sheet(datetime.combine(d, tm).replace(tzinfo=rules.TZ))
                save([ui.new_row(name, due, cat, course, effort)])

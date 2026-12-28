"""
TAMBAH TUGAS
Dua cara: tulis seperti chat (dibaca AI lewat n8n), atau isi formulir biasa.
"""
from datetime import datetime, time

import streamlit as st

from lib import importer, n8n, rules, sheets, ui
from lib.rules import CAT_EMOJI, EFFORT_LABEL, EFFORTS

st.title("➕ Tambah Tugas", anchor=False)
st.caption("Tulis seperti chat dan biarkan AI membacanya, isi formulir sendiri, atau import dari file Excel/CSV.")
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


if msg := st.session_state.pop("import_done", None):
    st.success(msg)
    st.toast("Import selesai 📥")

chat_tab, form_tab, import_tab = st.tabs(["💬 Tulis seperti chat", "📝 Isi formulir", "📥 Import file"])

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


# ---------- 3. Import dari file Excel / CSV ----------
with import_tab:
    st.caption("Masukkan banyak tugas sekaligus dari file **Excel (.xlsx)** atau **CSV**. "
               "Formatnya sama dengan hasil **Export** di halaman Tugas Saya, atau pakai template ini.")
    st.download_button("📄 Unduh template Excel", importer.template(), "azira-template-import.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       on_click="ignore")
    n_up = st.session_state.get("import_n", 0)  # ganti key = kosongkan uploader setelah import
    up = st.file_uploader("Pilih file", type=["xlsx", "csv"], key=f"import_file_{n_up}")
    if up:
        try:
            preview = importer.read(up.name, up.getvalue(), ui.my_tasks())
        except importer.FileProblem as e:
            st.error(f"⚠️ {e}")
            preview = []
        if preview:
            good = [r for r in preview if r["ok"]]
            skipped = len(preview) - len(good)
            st.write(f"**Cek dulu:** {len(good)} tugas siap diimpor"
                     + (f", {skipped} dilewati." if skipped else "."))
            st.dataframe([{k: r[k] for k in ("Tugas", "Kategori", "Mata kuliah", "Deadline", "Ukuran",
                                              "Status", "Catatan")} for r in preview],
                         width="stretch", hide_index=True)
            c1, c2 = st.columns(2)
            if c1.button(f"📥 Import {len(good)} tugas", type="primary", width="stretch", disabled=not good):
                rows = []
                for r in good:
                    row = ui.new_row(r["Tugas"], rules.to_sheet(r["due"]) if r["due"] else "",
                                     r["Kategori"], r["Mata kuliah"], r["effort"])
                    if r["done_at"]:
                        row.update({"Status": "Completed", "Completed At": rules.to_sheet(r["done_at"])})
                    rows.append(row)
                try:
                    sheets.add_tasks(rows)
                except Exception as e:  # noqa: BLE001
                    st.error(f"⚠️ Gagal menyimpan, coba lagi sebentar. ({e})")
                else:
                    st.session_state["import_done"] = (
                        f"✅ **{len(rows)} tugas berhasil diimpor.**"
                        + (f" {skipped} baris dilewati (sudah ada atau kosong)." if skipped else "")
                        + " Lihat di halaman **Tugas Saya**.")
                    st.session_state["import_n"] = n_up + 1
                    st.rerun()
            if c2.button("Batal", key="import_cancel", width="stretch"):
                st.session_state["import_n"] = n_up + 1
                st.rerun()

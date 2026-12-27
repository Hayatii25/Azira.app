"""
BERANDA (dashboard)
Rencana hari ini + progres, ringkasan angka, peringatan minggu padat, deadline terdekat.
"""
from datetime import timedelta

import streamlit as st

from lib import rules, sheets, ui

ui.show_messages()
tasks = ui.my_tasks()
pend = rules.pending(tasks)
n = rules.now()

st.title(f"Halo, {st.session_state.get('name', 'kamu')}! 👋")
st.caption(rules.fmt_day(n))

# --- Pengguna baru: belum punya tugas ---
if not tasks:
    st.info("👋 **Selamat datang di AZIRA!**\n\n"
            "📝 **Catat** tugas · ⏰ **Ingatkan** H-2 & H-1 · 🎯 **Rencanakan** 3 tugas tiap hari · "
            "🎉 **Apresiasi** setiap tugas yang selesai.\n\nMulai dengan menambahkan tugas pertamamu.")
    st.page_link("views/tambah.py", label="Tambah tugas pertama", icon="➕")
    st.stop()

# --- Ringkasan angka ---
week_ago = n - timedelta(days=7)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Belum selesai", len(pend))
c2.metric("Terlambat", sum(1 for t in pend if t.due and t.due < n))
c3.metric("Selesai 7 hari", sum(1 for t in tasks if t.done and t.completed_at and t.completed_at >= week_ago))
c4.metric("Streak 🔥", f"{rules.streak(tasks)} hari")

if crunch := rules.find_crunch(pend):
    st.warning(crunch)

# --- Rencana hari ini ---
st.subheader("🎯 Rencana hari ini")
plan = rules.today_plan(tasks)

if not plan:
    picks = rules.pick_plan(pend)
    if not picks:
        st.success("🎉 Tidak ada deadline 7 hari ke depan. Belum ada yang perlu direncanakan.")
    else:
        st.write("Belum ada rencana untuk hari ini. AZIRA akan memilih 3 tugas paling mendesak "
                 "(deadline dikurangi waktu pengerjaan).")
        if st.button("✨ Buat rencana hari ini", type="primary"):
            try:
                for t in picks:
                    sheets.update_task(t.id, {"Planned On": rules.today_str()})
                st.toast("Rencana hari ini dibuat! 🎯")
                st.rerun()
            except Exception as e:  # noqa: BLE001
                st.error(f"⚠️ Gagal menyimpan rencana, coba lagi. ({e})")
else:
    done = sum(1 for t in plan if t.done)
    st.progress(done / len(plan), text=f"**{done}/{len(plan)} selesai**")
    done_first = [t for t in plan if t.done] + sorted([t for t in plan if not t.done], key=rules.by_due)
    for t in done_first:
        ui.task_card(t, tasks, key="plan")
    if done == len(plan):
        st.success("🏆 **LUAR BIASA! Semua rencana hari ini selesai!** Lanjut ke tugas lain di *Tugas Saya*.")
    else:
        left = len(plan) - done
        st.caption("Satu lagi untuk 🏆!" if left == 1 else f"{left} lagi untuk 🏆!")

# --- Deadline terdekat (di luar rencana) ---
others = [t for t in pend if t.planned_on != rules.today_str()][:5]
if others:
    st.subheader("⏰ Deadline terdekat")
    for t in others:
        ui.task_card(t, tasks, key="next")

"""
TUGAS SAYA
Semua tugas, dikelompokkan per kategori (tab), dengan tombol ✅ untuk menandai selesai.
"""
import streamlit as st

from lib import rules, ui
from lib.rules import CAT_EMOJI, CATEGORIES

ui.show_messages()
tasks = ui.my_tasks()
pend = rules.pending(tasks)
done = sorted([t for t in tasks if t.done], key=lambda t: t.completed_at or rules.now(), reverse=True)

st.title("📋 Tugas Saya")
if crunch := rules.find_crunch(pend):
    st.warning(crunch)

cats = [c for c in CATEGORIES if c != "Lainnya" or any(t.category == "Lainnya" for t in pend)]
labels = [f"Semua ({len(pend)})"] + [f"{CAT_EMOJI[c]} {c}" for c in cats] + [f"✅ Selesai ({len(done)})"]
tabs = st.tabs(labels)

with tabs[0]:
    if not pend:
        st.success("🎉 Tidak ada tugas yang belum selesai.")
    for t in pend:
        ui.task_card(t, tasks, key="all")

for tab, cat in zip(tabs[1:-1], cats):
    with tab:
        items = [t for t in pend if t.category == cat]
        if not items:
            st.caption(f"Tidak ada tugas di kategori {cat}.")
        for t in items:
            ui.task_card(t, tasks, key=cat)

with tabs[-1]:
    if not done:
        st.caption("Belum ada tugas yang selesai.")
    for t in done[:30]:
        ui.task_card(t, tasks, key="done")

st.caption("🔴 lewat deadline · 🟠 < 24 jam · 🟡 < 3 hari · 🟢 santai · 📌 tanpa deadline")

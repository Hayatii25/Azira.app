"""
AZIRA — Asisten Zero-telat: Ingatkan, Rencanakan, Apresiasi
Titik masuk aplikasi: halaman masuk + navigasi antar halaman.

Jalankan:  streamlit run app.py
"""
import streamlit as st

from lib import sheets

st.set_page_config(page_title="AZIRA", page_icon="📚", layout="centered")


def login_page():
    st.title("📚 AZIRA")
    st.caption("Asisten Zero-telat: Ingatkan, Rencanakan, Apresiasi")
    st.write("Masuk dengan **Chat ID Telegram** kamu, supaya tugas di web sama dengan tugas di bot Telegram.")

    with st.form("login"):
        chat = st.text_input("Chat ID Telegram", placeholder="contoh: 5123987460")
        name = st.text_input("Nama panggilan (opsional)")
        submitted = st.form_submit_button("Masuk", type="primary", width="stretch")
    if submitted:
        chat = chat.strip()
        if not chat.lstrip("-").isdigit():
            st.error("Chat ID harus berupa angka.")
        else:
            st.session_state["chat_id"] = chat
            st.session_state["name"] = name.strip() or "kamu"
            st.rerun()

    with st.expander("Belum tahu Chat ID kamu?"):
        st.write("Kirim pesan apa saja ke **@userinfobot** di Telegram. Bot itu akan membalas dengan ID kamu.")
    if sheets.mode() == "demo":
        st.info("🧪 **Mode demo**: data diambil dari file lokal `data/demo_tasks.csv`. "
                "Coba masuk dengan Chat ID **12345**.")


if "chat_id" not in st.session_state:
    nav = st.navigation([st.Page(login_page, title="Masuk", icon="🔑")])
else:
    with st.sidebar:
        st.markdown(f"👤 **{st.session_state['name']}**")
        st.caption(f"Chat ID: {st.session_state['chat_id']}")
        if sheets.mode() == "demo":
            st.caption("🧪 Mode demo (data lokal)")
        if st.button("Keluar"):
            st.session_state.clear()
            st.rerun()
    nav = st.navigation([
        st.Page("views/beranda.py", title="Beranda", icon="🏠", default=True),
        st.Page("views/tugas.py", title="Tugas Saya", icon="📋"),
        st.Page("views/tambah.py", title="Tambah Tugas", icon="➕"),
    ])

nav.run()

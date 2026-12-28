"""
AZIRA — Asisten Zero-telat: Ingatkan, Rencanakan, Apresiasi
Titik masuk aplikasi: halaman masuk + navigasi antar halaman.

Jalankan:  streamlit run app.py
"""
import streamlit as st

from lib import login, sheets, ui

st.set_page_config(page_title="AZIRA", page_icon="📚", layout="wide")
st.logo("assets/logo.svg", size="large")
ui.apply_style()


def login_page():
    st.title("👋 Selamat datang", anchor=False)
    st.caption("Asisten Zero-telat: Ingatkan, Rencanakan, Apresiasi")

    # Mode demo tanpa bot Telegram: masuk langsung dengan Chat ID (data lokal saja)
    if not login.bot_token():
        if sheets.mode() == "google":
            st.error("🔒 Login aman belum diatur. Tambahkan `[telegram] bot_token` di secrets.toml.")
            return
        demo_login()
        return

    p = login.pending()
    if not p:
        st.write("Masuk dengan **Chat ID Telegram** kamu. Bot AZIRA akan mengirim **kode masuk** ke Telegram-mu.")
        with st.form("login"):
            chat = st.text_input("Chat ID Telegram", placeholder="contoh: 5123987460")
            name = st.text_input("Nama panggilan (opsional)")
            sent = st.form_submit_button("📨 Kirim kode ke Telegram", type="primary", width="stretch")
        if sent:
            chat = chat.strip()
            if not chat.lstrip("-").isdigit():
                st.error("Chat ID harus berupa angka.")
            else:
                with st.spinner("Mengirim kode…"):
                    err = login.send_code(chat, name.strip() or "kamu")
                if err:
                    st.error(err)
                else:
                    st.rerun()
        with st.expander("Belum tahu Chat ID kamu?"):
            st.write("Kirim pesan apa saja ke **@userinfobot** di Telegram. Bot itu akan membalas dengan ID kamu. "
                     "Pastikan kamu juga sudah pernah mengirim **/start** ke bot AZIRA.")
        return

    st.success(f"📨 Kode sudah dikirim ke Telegram untuk Chat ID **{login.masked(p['chat_id'])}**. "
               "Buka chat dengan bot AZIRA.")
    with st.form("code"):
        code = st.text_input("Kode masuk (6 digit)", max_chars=6, placeholder="6 angka dari bot AZIRA")
        ok = st.form_submit_button("🔓 Masuk", type="primary", width="stretch")
    if ok:
        err = login.check_code(code)
        if err:
            st.error(err)
        else:
            st.rerun()
    again, back = st.columns(2)
    if again.button("🔁 Kirim ulang kode", width="stretch"):
        err = login.send_code(p["chat_id"], p["name"])
        st.toast(err or "Kode baru sudah dikirim 📨")
    back.button("← Ganti Chat ID", on_click=login.cancel, width="stretch")


def demo_login():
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

# Lebar konten sama di semua halaman (halaman masuk lebih sempit)
width = 1200 if "chat_id" in st.session_state else 640
st.html(f"<style>.block-container {{max-width: {width}px}}</style>")

nav.run()

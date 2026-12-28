"""
LOGIN AMAN: kode 6 digit dikirim lewat bot Telegram AZIRA.

Cara kerjanya:
1. Pengguna mengetik Chat ID.
2. Aplikasi membuat kode acak dan bot mengirimnya ke Telegram pemilik Chat ID itu.
3. Pengguna mengetik kode itu. Hanya pemilik akun Telegram yang bisa melihatnya,
   jadi orang lain tidak bisa masuk walaupun tahu Chat ID-nya.

Pengaman: kode berlaku 5 menit, maksimal 5 kali salah, dan kode baru
baru bisa diminta 60 detik setelah kode sebelumnya (untuk semua orang, bukan per tab).
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time

import requests
import streamlit as st

API = "https://api.telegram.org"
CODE_TTL = 5 * 60      # detik
MAX_TRIES = 5
RESEND_WAIT = 60       # detik


def bot_token() -> str:
    try:
        return st.secrets["telegram"]["bot_token"]
    except Exception:
        return ""


@st.cache_resource
def _last_sent() -> dict[str, float]:
    """Kapan kode terakhir dikirim ke tiap Chat ID (dipakai bersama semua pengguna, anti-spam)."""
    return {}


def _hash(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


def pending() -> dict | None:
    return st.session_state.get("login_pending")


def cancel() -> None:
    st.session_state.pop("login_pending", None)


def send_code(chat_id: str, name: str) -> str | None:
    """Kirim kode baru. Kembalikan pesan error, atau None kalau berhasil."""
    wait = RESEND_WAIT - (time.time() - _last_sent().get(chat_id, 0))
    if wait > 0:
        return f"Tunggu {int(wait) + 1} detik sebelum meminta kode baru."

    code = f"{secrets.randbelow(10**6):06d}"
    text = (f"🔐 Kode masuk AZIRA kamu: <b>{code}</b>\n\n"
            "Berlaku 5 menit. Jangan berikan kode ini ke siapa pun.\n"
            "Kalau kamu tidak sedang masuk ke web AZIRA, abaikan pesan ini.")
    try:
        r = requests.post(f"{API}/bot{bot_token()}/sendMessage",
                          json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=15)
        data = r.json()
    except Exception:  # noqa: BLE001  (jangan tampilkan detail error: isinya memuat token bot)
        return "Gagal menghubungi Telegram. Coba lagi sebentar."
    if not data.get("ok"):
        desc = str(data.get("description", "")).lower()
        if "chat not found" in desc or "blocked" in desc or "deactivated" in desc:
            return ("Bot AZIRA belum bisa mengirim pesan ke Chat ID ini. Buka bot AZIRA di Telegram, "
                    "kirim /start, lalu coba lagi. Pastikan juga Chat ID-nya benar.")
        return "Gagal mengirim kode lewat Telegram. Coba lagi sebentar."

    _last_sent()[chat_id] = time.time()
    st.session_state["login_pending"] = {"chat_id": chat_id, "name": name, "hash": _hash(code),
                                         "expires": time.time() + CODE_TTL, "tries": 0}
    return None


def check_code(entered: str) -> str | None:
    """Cek kode. Kalau benar, pengguna masuk (None). Kalau salah, kembalikan pesan error."""
    p = pending()
    if not p:
        return "Minta kode dulu."
    if time.time() > p["expires"]:
        cancel()
        return "Kode sudah kedaluwarsa. Minta kode baru ya."
    entered = entered.strip().replace(" ", "")
    if not hmac.compare_digest(_hash(entered), p["hash"]):
        p["tries"] += 1
        left = MAX_TRIES - p["tries"]
        if left <= 0:
            cancel()
            return "Terlalu banyak percobaan salah. Minta kode baru ya."
        return f"Kode salah. Sisa percobaan: {left}."
    cancel()
    st.session_state["chat_id"] = p["chat_id"]
    st.session_state["name"] = p["name"]
    return None


def masked(chat_id: str) -> str:
    return "•" * max(0, len(chat_id) - 4) + chat_id[-4:]

"""
Memanggil n8n supaya AI membaca tugas dari kalimat biasa.

n8n punya jalur Webhook (lihat n8n/webhook_lane.json) yang menerima:
    {"text": "catat tugas basdat jumat jam 8 malam", "chat_id": "123"}
dan membalas:
    {"tasks": [{"task": "...", "due_date": "yyyy-MM-dd HH:mm", "category": "...",
                "course": "...", "effort": "small|medium|large", "guessed": ["effort"]}],
     "question": ""}
"""
from __future__ import annotations

import requests
import streamlit as st


def webhook_url() -> str:
    try:
        return st.secrets["n8n"]["parse_url"]
    except Exception:
        return ""


def parse_tasks(text: str, chat_id: str) -> dict:
    """Kembalikan {'tasks': [...], 'question': '...'} atau {'error': '...'}."""
    url = webhook_url()
    if not url:
        return {"error": "Webhook n8n belum diatur (isi [n8n] parse_url di secrets.toml)."}
    try:
        r = requests.post(url, json={"text": text, "chat_id": chat_id}, timeout=40)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list):  # n8n kadang membungkus dalam list
            data = data[0] if data else {}
        if data.get("error"):  # n8n jalan, tapi AI-nya gagal (misalnya kuota habis)
            return {"error": data["error"]}
        return {"tasks": data.get("tasks", []) or [], "question": data.get("question", "") or ""}
    except requests.Timeout:
        return {"error": "AI terlalu lama menjawab. Coba lagi ya."}
    except Exception as e:  # noqa: BLE001
        return {"error": f"Gagal menghubungi n8n: {e}"}

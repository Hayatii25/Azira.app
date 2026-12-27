# 📚 AZIRA Web

**AZIRA = Asisten Zero-telat: Ingatkan, Rencanakan, Apresiasi**

Versi web dari bot Telegram AZIRA, dibuat dengan **Streamlit**.
Web dan bot memakai **Google Sheet yang sama**, jadi tugas yang ditambah di web langsung muncul di Telegram, dan sebaliknya.

```
Streamlit (web)  ──baca/tulis──►  Google Sheet (tab Tasks)  ◄──baca/tulis──  n8n (bot Telegram)
      │                                                                          ▲
      └──── "Tulis seperti chat" ──► n8n Webhook (Lane 4) ──► AI Gemini ─────────┘
```

| Fitur | Halaman |
|---|---|
| Rencana 3 tugas hari ini + progres + 🏆 balon saat 3/3 | 🏠 Beranda |
| Ringkasan angka, streak 🔥, peringatan minggu padat | 🏠 Beranda |
| Tugas per kategori (tab), tombol ✅ selesai + apresiasi | 📋 Tugas Saya |
| Tambah tugas dengan AI (tulis seperti chat) atau formulir | ➕ Tambah Tugas |

---

## 1. Struktur folder

```
azira-web/
├─ app.py                  # halaman masuk + navigasi
├─ views/
│   ├─ beranda.py          # dashboard
│   ├─ tugas.py            # daftar tugas per kategori
│   └─ tambah.py           # tambah tugas (AI / formulir)
├─ lib/
│   ├─ rules.py            # aturan AZIRA (sama dengan bot n8n): kategori, rencana, apresiasi, streak
│   ├─ sheets.py           # baca/tulis Google Sheet (atau CSV lokal di mode demo)
│   ├─ n8n.py              # memanggil webhook n8n untuk AI
│   └─ ui.py               # kartu tugas, tombol selesai, pesan apresiasi
├─ n8n/
│   └─ webhook_lane.json   # Lane 4 untuk n8n (tinggal paste)
├─ data/
│   └─ demo_tasks_original.csv   # data contoh untuk mode demo
├─ .streamlit/
│   ├─ config.toml               # tema
│   └─ secrets.toml.example      # contoh rahasia (salin jadi secrets.toml)
└─ requirements.txt
```

Aturan sederhananya: **halaman (`views/`) hanya mengatur tampilan.** Semua logika ada di `lib/`, supaya tiap orang bisa mengerjakan halamannya sendiri tanpa bentrok.

---

## 2. Menjalankan di laptop (mode demo, tanpa Google)

Butuh Python 3.10 atau lebih baru.

```bash
git clone <URL-REPO>
cd azira-web
python -m venv .venv
```

Aktifkan virtual environment:
- **Windows:** `.venv\Scripts\activate`
- **Mac/Linux:** `source .venv/bin/activate`

```bash
pip install -r requirements.txt
streamlit run app.py
```

Browser akan terbuka. Masuk dengan Chat ID **12345** untuk melihat data contoh.

> Tanpa file `.streamlit/secrets.toml`, aplikasi otomatis berjalan di **mode demo** dan memakai `data/demo_tasks.csv`.
> Untuk mengulang data demo, hapus file `data/demo_tasks.csv`. File itu akan dibuat ulang dari salinan aslinya.

---

## 3. Menghubungkan ke Google Sheet asli

1. Buka **Google Cloud Console** → buat project baru (misalnya `azira`).
2. **APIs & Services → Library** → aktifkan **Google Sheets API**.
3. **APIs & Services → Credentials → Create credentials → Service account**. Beri nama, lalu selesai.
4. Buka service account tersebut → tab **Keys** → **Add key → JSON**. File JSON akan terunduh.
5. Buka Google Sheet AZIRA → **Share** → tambahkan email service account (`...@...iam.gserviceaccount.com`) sebagai **Editor**.
6. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi:
   - `[sheet] id`: bagian URL sheet di antara `/d/` dan `/edit`
   - `[gcp_service_account]`: salin semua isi file JSON tadi
7. Jalankan ulang `streamlit run app.py`. Mode demo hilang, dan kamu bisa masuk dengan Chat ID Telegram asli.

⚠️ **File JSON dan `secrets.toml` jangan pernah di-commit atau dikirim ke grup.**

---

## 4. Menghubungkan n8n (Lane 4: AI untuk web)

1. Buka `n8n/webhook_lane.json`, pilih semua (Ctrl+A), lalu salin.
2. Di n8n, buka workflow **AZIRA Assistant AI v4**, klik area kosong di kanvas, lalu tekan **Ctrl+V**. Muncul 4 node baru (Lane 4).
3. Pilih kredensial **Google Gemini** di node **Gemini (web)**.
4. Klik **Publish**.
5. Buka node **Web app webhook** → salin **Production URL** → isi di `secrets.toml` pada `[n8n] parse_url`.

Coba di halaman **Tambah Tugas → Tulis seperti chat**.

---

## 5. Online-kan (Streamlit Community Cloud)

1. Push repo ke GitHub.
2. Buka **share.streamlit.io** → login dengan GitHub → **Create app**.
3. Pilih repo, branch `main`, file `app.py`.
4. Di **Advanced settings → Secrets**, tempel seluruh isi `secrets.toml`.
5. **Deploy.** Setiap merge ke `main` akan memperbarui web secara otomatis.

---

## 6. Alur kerja Git (wajib untuk semua anggota)

1. **Jangan push langsung ke `main`.** Selalu lewat branch + Pull Request.
2. Sebelum mulai kerja:
   ```bash
   git checkout main
   git pull
   git checkout -b fitur/nama-fitur      # contoh: fitur/beranda-grafik
   ```
3. Commit kecil-kecil dengan pesan jelas:
   ```bash
   git add views/beranda.py
   git commit -m "Beranda: tambah grafik tugas per kategori"
   git push -u origin fitur/beranda-grafik
   ```
4. Buka **Pull Request** di GitHub → minta 1 teman review → **merge**.
5. Setelah merge, semua anggota `git pull` di `main`.

Tips menghindari bentrok: **satu orang = satu file halaman.** Kalau harus mengubah `lib/`, kabari grup dulu.

---

## 7. Pembagian tugas sampai presentasi (29 Des)

| | Anggota A | Anggota B | Anggota C |
|---|---|---|---|
| **Sab 26 (malam)** | Buat repo GitHub (private), upload kode ini, undang anggota | Jalankan mode demo di laptop | Jalankan mode demo di laptop |
| **Min 27** | Google service account + `secrets.toml` (Bagian 3); tes dengan data asli. Lalu: kembangkan **Beranda** | Kembangkan **Tugas Saya** (misalnya urutkan/filter, tampilan kartu) | Tempel **Lane 4** di n8n (Bagian 4), tes **Tambah Tugas** dengan AI asli |
| **Sen 28** | **Semua:** deploy (Bagian 5), tes web ↔ Telegram, perbaiki bug, **berhenti menambah fitur sore hari**, siapkan data demo, naskah demo, slide, **rekam video cadangan** | | |
| **Sel 29** | 🎤 **Presentasi** | | |

Ide pengembangan kalau ada waktu: grafik tugas per kategori, halaman Portfolio, import CSV (`st.file_uploader`), edit/hapus tugas.

---

## 8. Catatan

- **Login dengan Chat ID hanya untuk prototipe.** Siapa pun yang tahu Chat ID bisa masuk. Untuk versi sungguhan, ganti dengan login Google (`st.login`).
- **Uji coba n8n Cloud berakhir sekitar 30 Des.** Setelah itu bot, pengingat, dan AI web berhenti, kecuali berlangganan atau n8n dipasang sendiri (self-host). Simpan export workflow terbaru di folder `n8n/`.
- Aturan di `lib/rules.py` sengaja dibuat **sama dengan bot n8n** (rencana hari ini, apresiasi, minggu padat). Kalau aturan di salah satu diubah, ubah juga yang lain.

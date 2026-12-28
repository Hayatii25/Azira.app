"""
TUGAS SAYA
Halaman untuk melihat dan mengelola tugas AZIRA.
"""

import streamlit as st

from lib import rules, ui
from lib.rules import CAT_EMOJI, CATEGORIES


# ==================================
# DESAIN HALAMAN
# ==================================

st.markdown("""
<style>

/* Latar halaman */
.stApp {
    background-color: #F6F7FC;
}

/* Lebar halaman */
.block-container {
    max-width: 950px;
    padding-top: 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E9E8F2;
}

/* Judul halaman */
h1 {
    color: #252443 !important;
    font-weight: 700 !important;
}

/* Kartu statistik */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #ECEAF5;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(60, 45, 120, 0.05);
    transition: 0.2s ease;
}

/* Efek hover */
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(60, 45, 120, 0.12);
}

/* Label statistik */
[data-testid="stMetricLabel"] {
    color: #77758D;
    font-size: 14px;
}

/* Angka statistik */
[data-testid="stMetricValue"] {
    color: #7165D9;
    font-size: 32px;
    font-weight: 700;
}

/* Progress bar */
.stProgress [role="progressbar"] {
    background-color: #7165D9;
}

/* Kolom pencarian */
[data-testid="stTextInput"] input {
    background-color: #FFFFFF;
    border: 1px solid #E6E3F2;
    border-radius: 10px;
    padding: 12px;
}

/* Menu pengurutan */
[data-baseweb="select"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Tab kategori */
[data-testid="stTabs"] button {
    font-size: 14px;
    font-weight: 500;
}

/* Garis pemisah */
hr {
    border-color: #E9E8F2;
}

/* Banner AZIRA */
.azira-banner {
    background: linear-gradient(
        135deg,
        #7165D9,
        #9386E8
    );
    padding: 28px;
    border-radius: 18px;
    margin: 20px 0 25px 0;
    box-shadow: 0 8px 20px rgba(113, 101, 217, 0.20);
}

/* Judul banner */
.azira-banner h3 {
    color: #FFFFFF;
    margin: 0;
    font-size: 23px;
    font-weight: 650;
}

/* Keterangan banner */
.azira-banner p {
    color: #EDEBFF;
    font-size: 14px;
    margin-top: 10px;
}

/* Tulisan kecil banner */
.azira-banner .banner-label {
    color: #E4E0FF;
    font-size: 11px;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)


# ==================================
# MENGAMBIL DATA TUGAS
# ==================================

ui.show_messages()

tasks = ui.my_tasks()

pend = rules.pending(tasks)

done = sorted(
    [t for t in tasks if t.done],
    key=lambda t: t.completed_at or rules.now(),
    reverse=True
)


# ==================================
# JUDUL HALAMAN
# ==================================

st.title("Tugas Saya")

st.caption(
    "Satu langkah kecil untuk menyelesaikan tujuanmu."
)


# ==================================
# BANNER AZIRA
# ==================================

st.markdown("""
<div class="azira-banner">
<div class="banner-label">AZIRA — YOUR PRODUCTIVITY SPACE</div>
<h3>Tetap produktif, tanpa terburu-buru.</h3>
<p>Atur tugas, tentukan prioritas, dan selesaikan satu per satu.</p>
</div>
""", unsafe_allow_html=True)


# ==================================
# RINGKASAN TUGAS
# ==================================

total = len(pend) + len(done)

terlambat = len([
    t for t in pend
    if t.deadline is not None
    and t.deadline < rules.now()
])

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total tugas",
        value=total
    )

with col2:
    st.metric(
        label="Tugas aktif",
        value=len(pend)
    )

with col3:
    st.metric(
        label="Selesai",
        value=len(done)
    )

with col4:
    st.metric(
        label="Terlambat",
        value=terlambat
    )


# ==================================
# PROGRESS TUGAS
# ==================================

if total > 0:
    progress = len(done) / total
else:
    progress = 0

st.write("**Progress tugas**")

st.progress(progress)

st.caption(
    f"{len(done)} dari {total} tugas selesai "
    f"({progress * 100:.0f}%)"
)

st.divider()


# ==================================
# PERINGATAN DEADLINE
# ==================================

if crunch := rules.find_crunch(pend):
    st.warning(crunch)


# ==================================
# PENCARIAN DAN PENGURUTAN
# ==================================

col_search, col_sort = st.columns([2, 1])

with col_search:

    search = st.text_input(
        "Cari tugas",
        placeholder="🔍 Cari nama tugas...",
        label_visibility="collapsed"
    )

with col_sort:

    sort_by = st.selectbox(
        "Urutkan tugas",
        [
            "Deadline terdekat",
            "Deadline terjauh",
            "Nama tugas A–Z",
            "Nama tugas Z–A"
        ],
        label_visibility="collapsed"
    )


# ==================================
# FILTER PENCARIAN
# ==================================

if search:

    pend = [
        t for t in pend
        if search.lower() in t.title.lower()
    ]


# ==================================
# PENGURUTAN TUGAS
# ==================================

if sort_by == "Deadline terdekat":

    dengan_deadline = [
        t for t in pend
        if t.deadline is not None
    ]

    tanpa_deadline = [
        t for t in pend
        if t.deadline is None
    ]

    pend = sorted(
        dengan_deadline,
        key=lambda t: t.deadline
    ) + tanpa_deadline


elif sort_by == "Deadline terjauh":

    dengan_deadline = [
        t for t in pend
        if t.deadline is not None
    ]

    tanpa_deadline = [
        t for t in pend
        if t.deadline is None
    ]

    pend = sorted(
        dengan_deadline,
        key=lambda t: t.deadline,
        reverse=True
    ) + tanpa_deadline


elif sort_by == "Nama tugas A–Z":

    pend = sorted(
        pend,
        key=lambda t: t.title.lower()
    )


elif sort_by == "Nama tugas Z–A":

    pend = sorted(
        pend,
        key=lambda t: t.title.lower(),
        reverse=True
    )


# ==================================
# TAB KATEGORI
# ==================================

cats = [
    c for c in CATEGORIES
    if c != "Lainnya"
    or any(t.category == "Lainnya" for t in pend)
]

labels = (
    [f"Semua ({len(pend)})"]
    + [f"{CAT_EMOJI[c]} {c}" for c in cats]
    + [f"✓ Selesai ({len(done)})"]
)

tabs = st.tabs(labels)


# ==================================
# SEMUA TUGAS
# ==================================

with tabs[0]:

    if not pend:

        if search:
            st.info("Tugas tidak ditemukan.")

        else:
            st.success(
                "🎉 Belum ada tugas yang perlu dikerjakan."
            )

            st.caption(
                "Nikmati waktu luangmu atau "
                "tambahkan tugas baru."
            )

    for t in pend:

        ui.task_card(
            t,
            tasks,
            key="all"
        )


# ==================================
# TUGAS PER KATEGORI
# ==================================

for tab, cat in zip(tabs[1:-1], cats):

    with tab:

        items = [
            t for t in pend
            if t.category == cat
        ]

        if not items:

            st.caption(
                f"Tidak ada tugas di kategori {cat}."
            )

        for t in items:

            ui.task_card(
                t,
                tasks,
                key=cat
            )


# ==================================
# TUGAS SELESAI
# ==================================

with tabs[-1]:

    if not done:

        st.caption(
            "Belum ada tugas yang selesai."
        )

    for t in done[:30]:

        ui.task_card(
            t,
            tasks,
            key="done"
        )


# ==================================
# KETERANGAN WARNA
# ==================================

st.divider()

st.caption(
    "🔴 Lewat deadline  ·  "
    "🟠 Kurang dari 24 jam  ·  "
    "🟡 Kurang dari 3 hari  ·  "
    "🟢 Santai  ·  "
    "📌 Tanpa deadline"
)
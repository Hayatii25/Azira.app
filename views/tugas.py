"""
AZIRA - TUGAS SAYA
Halaman pengelolaan tugas mahasiswa.
"""

import streamlit as st
from datetime import timedelta

from lib import rules, ui
from lib.rules import CAT_EMOJI, CATEGORIES


# ==================================
# 1. DESAIN HALAMAN AZIRA
# ==================================

st.markdown("""
<style>

/* Background halaman */
.stApp {
    background-color: #F6F7FC;
}

/* Ukuran halaman */
.block-container {
    max-width: 950px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E9E8F2;
}

/* Judul */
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
    box-shadow: 0 4px 15px rgba(60,45,120,0.05);
    transition: 0.2s ease;
}

/* Animasi kartu */
[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgba(60,45,120,0.12);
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

/* Pencarian */
[data-testid="stTextInput"] input {
    background-color: #FFFFFF;
    border-radius: 10px;
    border: 1px solid #E6E3F2;
    padding: 12px;
}

/* Dropdown */
[data-baseweb="select"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Tab */
[data-testid="stTabs"] button {
    font-size: 14px;
    font-weight: 500;
}

/* Banner utama */
.azira-banner {
    background: linear-gradient(135deg, #7165D9, #9386E8);
    padding: 28px;
    border-radius: 18px;
    margin: 20px 0 25px 0;
    box-shadow: 0 8px 20px rgba(113,101,217,0.20);
}

/* Tulisan kecil banner */
.azira-banner .banner-label {
    color: #E4E0FF;
    font-size: 11px;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
}

/* Judul banner */
.azira-banner h3 {
    color: #FFFFFF;
    margin: 0;
    font-size: 24px;
    font-weight: 650;
}

/* Deskripsi banner */
.azira-banner p {
    color: #EDEBFF;
    font-size: 14px;
    margin-top: 10px;
}

/* Judul section */
.section-title {
    color: #252443;
    font-size: 20px;
    font-weight: 700;
    margin-top: 15px;
}

/* Progress bar */
.azira-progress-bg {
    width: 100%;
    height: 9px;
    background-color: #E4E1F4;
    border-radius: 10px;
    overflow: hidden;
}

.azira-progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #7165D9, #A18CF2);
    border-radius: 10px;
}

/* Garis pemisah */
hr {
    border-color: #E9E8F2;
}

</style>
""", unsafe_allow_html=True)


# ==================================
# 2. MENGAMBIL DATA TUGAS
# ==================================

ui.show_messages()

tasks = ui.my_tasks()

# Tugas yang belum selesai
pend = rules.pending(tasks)

# Tugas yang sudah selesai
done = sorted(
    [t for t in tasks if t.done],
    key=lambda t: t.completed_at or rules.now(),
    reverse=True
)

# Menyimpan salinan untuk pencarian dan filter
filtered_pend = pend.copy()
filtered_done = done.copy()


# ==================================
# 3. JUDUL HALAMAN
# ==================================

st.title("Tugas Saya")

st.caption(
    "Kelola tugas, tentukan prioritas, "
    "dan capai targetmu setiap hari."
)


# ==================================
# 4. BANNER AZIRA
# ==================================

st.markdown("""
<div class="azira-banner">
<div class="banner-label">AZIRA — STUDENT PRODUCTIVITY</div>
<h3>Produktif tanpa merasa terbebani.</h3>
<p>Satu tugas, satu langkah, satu pencapaian.</p>
</div>
""", unsafe_allow_html=True)


# ==================================
# 5. PERHITUNGAN STATISTIK
# ==================================

total = len(pend) + len(done)

terlambat = len([
    t for t in pend
    if t.deadline is not None
    and t.deadline < rules.now()
])

hari_ini = rules.now().date()

tugas_hari_ini = [
    t for t in pend
    if t.deadline is not None
    and t.deadline.date() == hari_ini
]


# ==================================
# 6. KARTU STATISTIK
# ==================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="📚 Total tugas",
        value=total
    )

with col2:
    st.metric(
        label="📝 Tugas aktif",
        value=len(pend)
    )

with col3:
    st.metric(
        label="🎉 Selesai",
        value=len(done)
    )

with col4:
    st.metric(
        label="🔴 Terlambat",
        value=terlambat
    )


# ==================================
# 7. PROGRESS PENYELESAIAN
# ==================================

if total > 0:
    progress = len(done) / total
else:
    progress = 0

persentase = progress * 100

st.write("**Progress penyelesaian tugas**")

st.markdown(
    f"""
<div class="azira-progress-bg">
<div class="azira-progress-fill"
style="width: {persentase}%">
</div>
</div>
""",
    unsafe_allow_html=True
)

st.caption(
    f"{len(done)} dari {total} tugas selesai "
    f"({persentase:.0f}%)"
)


# ==================================
# 8. FOKUS HARI INI
# ==================================

st.divider()

st.markdown(
    '<div class="section-title">🎯 Fokus Hari Ini</div>',
    unsafe_allow_html=True
)

st.caption(
    "Tugas yang sebaiknya kamu prioritaskan."
)

# Mengambil tugas yang memiliki deadline
priority_tasks = [
    t for t in pend
    if t.deadline is not None
]

# Mengurutkan deadline paling dekat
priority_tasks = sorted(
    priority_tasks,
    key=lambda t: t.deadline
)

# Mengambil maksimal 3 tugas
priority_tasks = priority_tasks[:3]

if priority_tasks:

    for index, t in enumerate(priority_tasks):

        sisa_hari = (
            t.deadline.date() - hari_ini
        ).days

        if t.deadline < rules.now():

            status = "🔴 Terlambat"
            warna = "red"

        elif sisa_hari == 0:

            status = "🟠 Hari ini"
            warna = "orange"

        elif sisa_hari == 1:

            status = "🟡 Besok"
            warna = "orange"

        else:

            status = f"🟢 {sisa_hari} hari lagi"
            warna = "green"

        with st.container(border=True):

            col_task, col_status = st.columns([3, 1])

            with col_task:

                st.write(
                    f"**{index + 1}. {t.title}**"
                )

                st.caption(
                    f"{CAT_EMOJI.get(t.category, '📌')} "
                    f"{t.category}"
                )

                st.caption(
                    "Deadline: "
                    f"{t.deadline.strftime('%d %B %Y, %H:%M')}"
                )

            with col_status:

                st.markdown(
                    f":{warna}[**{status}**]"
                )

else:

    st.info(
        "Belum ada tugas yang memiliki deadline."
    )


# ==================================
# 9. PERINGATAN DEADLINE
# ==================================

if crunch := rules.find_crunch(pend):

    st.warning(crunch)


# ==================================
# 10. PENCARIAN DAN PENGURUTAN
# ==================================

st.divider()

st.markdown(
    '<div class="section-title">📋 Daftar Tugas</div>',
    unsafe_allow_html=True
)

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
# 11. FILTER DEADLINE
# ==================================

def reset_filter_deadline():
    st.session_state["filter_deadline"] = "Semua deadline"


col_filter, col_reset = st.columns([3, 1])

with col_filter:

    filter_deadline = st.selectbox(
        "Filter deadline",
        [
            "Semua deadline",
            "Hari ini",
            "Besok",
            "7 hari ke depan",
            "Terlambat",
            "Tanpa deadline"
        ],
        key="filter_deadline"
    )

with col_reset:

    st.write("")

    st.button(
        "Reset filter",
        use_container_width=True,
        on_click=reset_filter_deadline
    )


# ==================================
# 12. FILTER PENCARIAN
# ==================================

if search:

    filtered_pend = [
        t for t in filtered_pend
        if search.lower() in t.title.lower()
    ]

    filtered_done = [
        t for t in filtered_done
        if search.lower() in t.title.lower()
    ]


# ==================================
# 13. FILTER BERDASARKAN DEADLINE
# ==================================

if filter_deadline == "Hari ini":

    filtered_pend = [
        t for t in filtered_pend
        if t.deadline is not None
        and t.deadline.date() == hari_ini
    ]


elif filter_deadline == "Besok":

    besok = hari_ini + timedelta(days=1)

    filtered_pend = [
        t for t in filtered_pend
        if t.deadline is not None
        and t.deadline.date() == besok
    ]


elif filter_deadline == "7 hari ke depan":

    filtered_pend = [
        t for t in filtered_pend
        if t.deadline is not None
        and hari_ini <= t.deadline.date()
        <= hari_ini + timedelta(days=7)
    ]


elif filter_deadline == "Terlambat":

    filtered_pend = [
        t for t in filtered_pend
        if t.deadline is not None
        and t.deadline < rules.now()
    ]


elif filter_deadline == "Tanpa deadline":

    filtered_pend = [
        t for t in filtered_pend
        if t.deadline is None
    ]


# ==================================
# 14. PENGURUTAN TUGAS
# ==================================

if sort_by == "Deadline terdekat":

    dengan_deadline = [
        t for t in filtered_pend
        if t.deadline is not None
    ]

    tanpa_deadline = [
        t for t in filtered_pend
        if t.deadline is None
    ]

    filtered_pend = sorted(
        dengan_deadline,
        key=lambda t: t.deadline
    ) + tanpa_deadline


elif sort_by == "Deadline terjauh":

    dengan_deadline = [
        t for t in filtered_pend
        if t.deadline is not None
    ]

    tanpa_deadline = [
        t for t in filtered_pend
        if t.deadline is None
    ]

    filtered_pend = sorted(
        dengan_deadline,
        key=lambda t: t.deadline,
        reverse=True
    ) + tanpa_deadline


elif sort_by == "Nama tugas A–Z":

    filtered_pend = sorted(
        filtered_pend,
        key=lambda t: t.title.lower()
    )


elif sort_by == "Nama tugas Z–A":

    filtered_pend = sorted(
        filtered_pend,
        key=lambda t: t.title.lower(),
        reverse=True
    )


# ==================================
# 15. TAB KATEGORI
# ==================================

cats = [
    c for c in CATEGORIES
    if c != "Lainnya"
    or any(
        t.category == "Lainnya"
        for t in pend
    )
]

labels = (
    [f"Semua ({len(filtered_pend)})"]
    + [
        f"{CAT_EMOJI[c]} {c}"
        for c in cats
    ]
    + [f"✓ Selesai ({len(filtered_done)})"]
)

tabs = st.tabs(labels)


# ==================================
# 16. SEMUA TUGAS
# ==================================

with tabs[0]:

    if not filtered_pend:

        if search or filter_deadline != "Semua deadline":

            st.info(
                "Tidak ada tugas yang sesuai "
                "dengan pencarian atau filter."
            )

        else:

            st.success(
                "🎉 Tidak ada tugas yang belum selesai."
            )

            st.caption(
                "Nikmati waktu luangmu atau "
                "tambahkan tugas baru."
            )

    for t in filtered_pend:

        ui.task_card(
            t,
            tasks,
            key="all"
        )


# ==================================
# 17. TUGAS BERDASARKAN KATEGORI
# ==================================

for tab, cat in zip(tabs[1:-1], cats):

    with tab:

        items = [
            t for t in filtered_pend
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
# 18. TUGAS SELESAI
# ==================================

with tabs[-1]:

    if not filtered_done:

        if search:

            st.info(
                "Tugas selesai tidak ditemukan."
            )

        else:

            st.caption(
                "Belum ada tugas yang selesai."
            )

    for t in filtered_done[:30]:

        ui.task_card(
            t,
            tasks,
            key="done"
        )


# ==================================
# 19. KETERANGAN WARNA
# ==================================

st.divider()

st.caption(
    "🔴 Lewat deadline  ·  "
    "🟠 Kurang dari 24 jam  ·  "
    "🟡 Kurang dari 3 hari  ·  "
    "🟢 Santai  ·  "
    "📌 Tanpa deadline"
)

st.caption(
    "AZIRA — Student Productivity Assistant"
)
"""
AZIRA - TUGAS SAYA
Halaman pengelolaan tugas mahasiswa.
"""

import streamlit as st
from datetime import timedelta

from lib import export, rules, ui
from lib.rules import CAT_EMOJI, CATEGORIES


# ==================================
# 1. DESAIN HALAMAN AZIRA
# ==================================

st.markdown("""
<style>

/* Kartu statistik */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #ECEAF5;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(15,23,42,0.05);
    transition: 0.2s ease;
}

/* Animasi kartu */
[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgba(15,23,42,0.12);
}

/* Label statistik */
[data-testid="stMetricLabel"] {
    color: #77758D;
    font-size: 14px;
}

/* Angka statistik */
[data-testid="stMetricValue"] {
    color: #111827;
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
    background: linear-gradient(135deg, #4F46E5, #6366F1);
    padding: 12px 20px;
    border-radius: 14px;
    margin: 4px 0 16px 0;
    box-shadow: 0 8px 20px rgba(79,70,229,0.20);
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
    padding: 0;
    font-size: 16px;
    font-weight: 650;
}

.azira-banner h3 span {
    color: #E0E7FF;
    font-weight: 500;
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
    background: linear-gradient(90deg, #4F46E5, #818CF8);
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

st.title("📋 Tugas Saya", anchor=False)

st.caption(
    "Kelola tugas, tentukan prioritas, "
    "dan capai targetmu setiap hari."
)


# ==================================
# 4. BANNER AZIRA
# ==================================

st.markdown("""
<div class="azira-banner">
<h3>Produktif tanpa merasa terbebani. <span>Satu tugas, satu langkah, satu pencapaian.</span></h3>
</div>
""", unsafe_allow_html=True)


# ==================================
# 5. PERHITUNGAN STATISTIK
# ==================================

total = len(pend) + len(done)

terlambat = len([
    t for t in pend
    if t.due is not None
    and t.due < rules.now()
])

hari_ini = rules.now().date()

tugas_hari_ini = [
    t for t in pend
    if t.due is not None
    and t.due.date() == hari_ini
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
# 8. RENCANA HARI INI ADA DI BERANDA
# ==================================

st.page_link("views/beranda.py", label="Lihat rencana 3 tugas hari ini di Beranda", icon="🎯")


# ==================================
# 10. PENCARIAN DAN PENGURUTAN
# ==================================

st.divider()

head, export_box = st.columns([4, 1], vertical_alignment="bottom")
head.subheader("📋 Daftar Tugas", anchor=False)

# Export semua tugas (belum selesai + selesai)
with export_box.popover("⬇️ Export", width="stretch"):
    st.caption(f"Semua tugasmu ({len(tasks)} tugas), termasuk yang sudah selesai.")
    stamp = rules.now().strftime("%Y-%m-%d")
    st.download_button("📊 Excel (.xlsx)", export.to_excel(tasks), f"azira-tugas-{stamp}.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       on_click="ignore", width="stretch")
    st.download_button("📄 CSV", export.to_csv(tasks), f"azira-tugas-{stamp}.csv",
                       mime="text/csv", on_click="ignore", width="stretch")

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
        width="stretch",
        on_click=reset_filter_deadline
    )


# ==================================
# 12. FILTER PENCARIAN
# ==================================

if search:

    filtered_pend = [
        t for t in filtered_pend
        if search.lower() in t.name.lower()
    ]

    filtered_done = [
        t for t in filtered_done
        if search.lower() in t.name.lower()
    ]


# ==================================
# 13. FILTER BERDASARKAN DEADLINE
# ==================================

if filter_deadline == "Hari ini":

    filtered_pend = [
        t for t in filtered_pend
        if t.due is not None
        and t.due.date() == hari_ini
    ]


elif filter_deadline == "Besok":

    besok = hari_ini + timedelta(days=1)

    filtered_pend = [
        t for t in filtered_pend
        if t.due is not None
        and t.due.date() == besok
    ]


elif filter_deadline == "7 hari ke depan":

    filtered_pend = [
        t for t in filtered_pend
        if t.due is not None
        and hari_ini <= t.due.date()
        <= hari_ini + timedelta(days=7)
    ]


elif filter_deadline == "Terlambat":

    filtered_pend = [
        t for t in filtered_pend
        if t.due is not None
        and t.due < rules.now()
    ]


elif filter_deadline == "Tanpa deadline":

    filtered_pend = [
        t for t in filtered_pend
        if t.due is None
    ]


# ==================================
# 14. PENGURUTAN TUGAS
# ==================================

if sort_by == "Deadline terdekat":

    dengan_deadline = [
        t for t in filtered_pend
        if t.due is not None
    ]

    tanpa_deadline = [
        t for t in filtered_pend
        if t.due is None
    ]

    filtered_pend = sorted(
        dengan_deadline,
        key=lambda t: t.due
    ) + tanpa_deadline


elif sort_by == "Deadline terjauh":

    dengan_deadline = [
        t for t in filtered_pend
        if t.due is not None
    ]

    tanpa_deadline = [
        t for t in filtered_pend
        if t.due is None
    ]

    filtered_pend = sorted(
        dengan_deadline,
        key=lambda t: t.due,
        reverse=True
    ) + tanpa_deadline


elif sort_by == "Nama tugas A–Z":

    filtered_pend = sorted(
        filtered_pend,
        key=lambda t: t.name.lower()
    )


elif sort_by == "Nama tugas Z–A":

    filtered_pend = sorted(
        filtered_pend,
        key=lambda t: t.name.lower(),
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

ui.legend(inline=True)


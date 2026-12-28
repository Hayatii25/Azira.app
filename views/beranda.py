"""BERANDA: tampilan mengikuti desain HTML, datanya tugas asli."""
from datetime import timedelta
from html import escape

import streamlit as st

from lib import n8n, rules, sheets, ui
from lib.rules import CAT_EMOJI, CATEGORIES, EFFORTS

st.set_page_config(layout="wide")

CARD = "background:#fff;border:1px solid #e3e8f2;box-shadow:0 4px 14px #0f172a0a;"
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
.stApp {background:#f3f6fb}
.stApp h1,.stApp h3,.stApp p,.az {font-family:'Plus Jakarta Sans',sans-serif}
.block-container {max-width:1200px}
.stats {display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));CARD border-radius:18px;text-align:center;padding:16px}
.stats small {display:block;color:#5f6c82;font-weight:600}
.stats b {font-size:26px}
.warn {background:#fff5cc;border:1px solid #fde68a;color:#6b4e00;border-radius:14px;padding:13px 18px;font-weight:600}
[class*="st-key-card_"] {CARD border-radius:14px;padding:12px 16px}
[class*="st-key-card_red"] {border-left:3px solid #e11d48}
[class*="st-key-side_"] {CARD border-radius:18px;padding:18px 20px}
.dot {display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:10px}
.sub {color:#8390a6;font-size:13px;margin-left:21px}
[class*="st-key-plan-"] button,[class*="st-key-next-"] button {background:#ecfdf5;border:1.5px solid #86efac;color:#16a34a}
[class*="st-key-cat_"] button {justify-content:flex-start;border-color:transparent;padding-bottom:16px}
</style>""".replace("CARD", CARD)
st.html(CSS)

COLORS = {"🔴": "#ef4444", "🟠": "#f59e0b", "🟡": "#facc15", "🟢": "#22c55e", "📌": "#94a3b8"}
BARS = {"Kuliah": "#2563eb", "Harian": "#f59e0b", "Proyek Pribadi": "#8b5cf6",
        "Organisasi": "#10b981", "Lainnya": "#94a3b8"}


def restore(task_id):
    try:
        sheets.update_task(task_id, {"Status": "Pending", "Completed At": ""})
    except Exception as e:  # noqa: BLE001
        st.session_state["error"] = f"⚠️ Gagal memulihkan, coba lagi. ({e})"


def card(t, section):
    color = "red" if t.flag == "🔴" else "ok"
    with st.container(key=f"card_{color}_{section}_{t.id}"):
        info, action = st.columns([9, 1], vertical_alignment="center")
        meta = [rules.fmt_dt(t.due), t.course,
                f"ukuran {rules.EFFORT_LABEL.get(t.effort, t.effort)}" if t.effort else ""]
        info.html(f'<div class="az"><span class="dot" style="background:{COLORS[t.flag]}"></span>'
                  f'<b>{CAT_EMOJI[t.category]} {escape(t.name)}</b>'
                  f'<div class="sub">📅 {escape(" · ".join(m for m in meta if m))}</div></div>')
        action.button("✓", key=f"{section}-{t.id}", help="Tandai selesai",
                      on_click=ui.mark_done, args=(t, tasks))


ui.show_messages()
tasks = ui.my_tasks()
pend = rules.pending(tasks)
n = rules.now()

# --- Header ---
brand, todo, add, badge = st.columns([5, 1, 1.3, 1.2], vertical_alignment="center")
brand.markdown("### :blue[▲] AZIRA")
todo.page_link("views/tugas.py", label="Tugas", icon="✅")
add.page_link("views/tambah.py", label="Tambah", icon="➕")
if sheets.mode() == "demo":
    badge.markdown(":green-badge[● Mode Demo]")

st.title(f"Halo, {st.session_state.get('name', 'kamu')}! 👋")
st.caption(rules.fmt_day(n))

# --- Catat tugas cepat (dibaca AI, sama seperti halaman Tambah Tugas) ---
with st.form("quick", border=False):
    box, send = st.columns([5, 1], vertical_alignment="bottom")
    text = box.text_input("Catat tugas cepat", placeholder="Misalnya: kuis jarkom senin")
    sent = send.form_submit_button("🤖 Catat", type="primary", width="stretch")

if sent:
    st.session_state.pop("quick_draft", None)
    if not text.strip():
        st.warning("Tulis tugasnya dulu ya.")
    else:
        with st.spinner("AZIRA sedang membaca…"):
            result = n8n.parse_tasks(text, ui.chat_id())
        if "error" in result:
            st.error(result["error"] + " Kamu tetap bisa mencatat lewat **Tambah**.")
        elif not result["tasks"]:
            st.info(f"🤔 {result['question'] or 'Tugasnya belum terbaca, coba tulis lebih jelas.'}")
        else:
            rows = []
            for d in result["tasks"]:
                cat = rules.to_category(d.get("category"))
                due = str(d.get("due_date") or "").strip()
                rows.append(ui.new_row(
                    str(d.get("task", "")), due if rules.parse_date(due) else "",
                    cat if cat in CATEGORIES else "Kuliah", str(d.get("course") or ""),
                    d.get("effort") if d.get("effort") in EFFORTS else "medium"))
            st.session_state["quick_draft"] = rows

# AI bisa salah menebak, jadi pengguna mengecek dulu sebelum disimpan
if draft := st.session_state.get("quick_draft"):
    for r in draft:
        when = rules.fmt_dt(rules.parse_date(r["Due Dates"])) or "tanpa deadline"
        st.info(f"📝 **{r['Task']}** · {when} · {r['Category']}")
    yes, no = st.columns(2)
    if yes.button("💾 Simpan", key="quick_save", width="stretch"):
        try:
            sheets.add_tasks(draft)
            st.session_state.pop("quick_draft")
            st.rerun()
        except Exception as e:  # noqa: BLE001
            st.error(f"⚠️ Gagal menyimpan, coba lagi. ({e})")
    if no.button("Batal", key="quick_cancel", width="stretch"):
        st.session_state.pop("quick_draft")
        st.rerun()

if not tasks:
    st.info("Belum ada tugas. Klik **Tambah** untuk mencatat tugas pertamamu.")
    st.stop()

# --- Statistik ---
week_ago = n - timedelta(days=7)
stats = [("✅ Belum selesai", len(pend), "#111827"),
         ("📅 Terlambat", sum(1 for t in pend if t.due and t.due < n), "#e11d48"),
         ("🕒 Selesai 7 hari", sum(1 for t in tasks if t.done and t.completed_at
                                   and t.completed_at >= week_ago), "#16a34a"),
         ("🔥 Streak", f"{rules.streak(tasks)} hari", "#111827")]
st.html('<div class="az stats">' + "".join(
    f'<div><small>{a}</small><b style="color:{c}">{b}</b></div>' for a, b, c in stats) + "</div>")
if crunch := rules.find_crunch(pend):
    st.html(f'<div class="az warn">{escape(crunch.replace("**", ""))}</div>')

left, right = st.columns([1.65, 1], gap="medium")
picked = st.session_state.get("picked")

with left:
    st.subheader("🎯 Rencana hari ini")
    plan = rules.today_plan(tasks)
    if plan:
        done = sum(1 for t in plan if t.done)
        st.progress(done / len(plan), text=f"**{done}/{len(plan)} selesai**")
        for t in sorted((t for t in plan if not t.done), key=rules.by_due):
            card(t, "plan")
        if done == len(plan):
            st.success("🏆 Mantap, semua rencana hari ini tuntas!")
        else:
            st.caption(f"{len(plan) - done} lagi untuk 🏆!")
    elif picks := rules.pick_plan(pend):
        if st.button("✨ Buat rencana hari ini", type="primary"):
            try:
                for t in picks:
                    sheets.update_task(t.id, {"Planned On": rules.today_str()})
                st.rerun()
            except Exception as e:  # noqa: BLE001
                st.error(f"⚠️ Gagal menyimpan rencana, coba lagi. ({e})")
    else:
        st.success("🎉 Belum ada yang perlu direncanakan.")

    st.subheader("⏰ Deadline terdekat")
    if picked:
        st.caption(f"Filter: {picked} (klik kategorinya lagi untuk menghapus)")
        items = [t for t in pend if t.category == picked]
    else:
        items = [t for t in pend if t.planned_on != rules.today_str()]
    if not items:
        st.info("Tidak ada tugas tersisa di daftar ini.")
    for t in items[:5]:
        card(t, "next")
    if len(items) > 5:
        with st.expander(f"Lihat {len(items) - 5} tugas lainnya"):
            for t in items[5:]:
                card(t, "next")

with right:
    with st.container(key="side_chart"):
        st.markdown("**📊 Tugas per kategori** · klik untuk filter")
        counts = {c: sum(1 for t in pend if t.category == c) for c in CATEGORIES}
        top = max(1, *counts.values())
        for i, c in enumerate(CATEGORIES):
            if c == "Lainnya" and not counts[c]:
                continue
            w = round(counts[c] / top * 100)
            st.html(f"<style>.st-key-cat_{i} button{{background:linear-gradient(90deg,{BARS[c]} {w}%,"
                    f"#edf2f7 {w}%) bottom/100% 8px no-repeat {'#eaf2ff' if picked == c else '#fff'}}}</style>")
            st.button(f"{CAT_EMOJI[c]} {c} · {counts[c]}", key=f"cat_{i}", width="stretch",
                      on_click=st.session_state.__setitem__,
                      args=("picked", None if picked == c else c))

    with st.container(key="side_legend"):
        st.markdown("**Arti warna deadline**")
        st.html('<div class="az">' + "".join(
            f'<div><span class="dot" style="background:{COLORS[k]}"></span>{v}</div>' for k, v in [
                ("🔴", "Lewat deadline"), ("🟠", "&lt; 24 jam"), ("🟡", "&lt; 3 hari"),
                ("🟢", "Santai"), ("📌", "Tanpa deadline")]) + "</div>")

    with st.container(key="side_done"):
        st.markdown("**✅ Selesai baru-baru ini**")
        recent = sorted((t for t in tasks if t.done and t.completed_at),
                        key=lambda t: t.completed_at, reverse=True)[:3]
        if not recent:
            st.caption("Belum ada tugas selesai.")
        for t in recent:
            info, action = st.columns([3, 2], vertical_alignment="center")
            info.markdown(f"~~{t.name}~~")
            info.caption(rules.fmt_dt(t.completed_at))
            action.button("Pulihkan", key=f"restore-{t.id}", on_click=restore, args=(t.id,))
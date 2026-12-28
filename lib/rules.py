"""
Aturan AZIRA (sama persis dengan bot n8n).

File ini TIDAK tahu apa-apa soal Streamlit atau Google Sheets.
Isinya hanya logika: membaca tanggal, kategori, rencana hari ini, apresiasi, streak, dll.
Jadi mudah dites dan dipakai di semua halaman.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Jakarta")

# Urutan kolom di sheet "Tasks" (harus sama dengan header baris 1)
COLUMNS = [
    "Task ID", "Task", "Chat ID", "Status", "Created At", "Due Dates",
    "Category", "Course", "Effort", "Completed At", "Planned On", "Reminded",
]

CATEGORIES = ["Kuliah", "Proyek Pribadi", "Harian", "Organisasi", "Lainnya"]
CAT_EMOJI = {"Kuliah": "📚", "Proyek Pribadi": "💻", "Harian": "🏠", "Organisasi": "🤝", "Lainnya": "📌"}
EFFORTS = ["small", "medium", "large"]
EFFORT_LABEL = {"small": "kecil", "medium": "sedang", "large": "besar"}
NEED_HOURS = {"large": 48, "medium": 24, "small": 0}  # waktu pengerjaan untuk aturan rencana

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
HARI_PENDEK = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def now() -> datetime:
    return datetime.now(TZ)


# ---------- Tanggal ----------
def parse_date(value) -> datetime | None:
    """Baca tanggal dari sheet, apa pun bentuknya. Hanya tanggal (tanpa jam) -> 23:59."""
    if value is None or str(value).strip() == "":
        return None
    if isinstance(value, (int, float)):  # nomor seri Google Sheets
        return (datetime(1899, 12, 30) + timedelta(days=float(value))).replace(tzinfo=TZ)
    s = str(value).strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=TZ)
        except ValueError:
            pass
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).replace(hour=23, minute=59, tzinfo=TZ)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=TZ)
    except ValueError:
        return None


def fmt_dt(d: datetime | None) -> str:
    """2026-12-18 20:00 -> 'Jum, 18 Des 20:00'"""
    if not d:
        return "tanpa deadline"
    return f"{HARI_PENDEK[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d:%H:%M}"


def fmt_due(d: datetime | None, ref: datetime | None = None) -> str:
    """Deadline yang mudah dibaca: 'Terlambat 1 hari', 'Hari ini, 21:00', 'Besok, 08:00', 'Kam, 31 Des 23:59 · 2 hari lagi'."""
    if not d:
        return "tanpa deadline"
    ref = ref or now()
    secs = (d - ref).total_seconds()
    if secs < 0:  # sudah lewat
        hours = -secs / 3600
        if hours < 1:
            return "Baru saja lewat"
        late = f"{int(hours)} jam" if hours < 24 else f"{int(hours // 24)} hari"
        return f"Terlambat {late} ({fmt_dt(d)})"
    days = (d.date() - ref.date()).days
    if days == 0:
        return f"Hari ini, {d:%H:%M}"
    if days == 1:
        return f"Besok, {d:%H:%M}"
    return f"{fmt_dt(d)} · {days} hari lagi"


def fmt_day(d: datetime) -> str:
    """-> 'Sabtu, 26 Des'"""
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]}"


def to_sheet(d: datetime) -> str:
    return d.strftime("%Y-%m-%d %H:%M")


# ---------- Kategori ----------
def to_category(value, course="") -> str:
    v = str(value or "").strip().lower()
    if re.search(r"kuliah|school|akademik|college|class", v):
        return "Kuliah"
    if re.search(r"proyek|project|pribadi|personal", v):
        return "Proyek Pribadi"
    if re.search(r"harian|daily|rumah|home|sehari", v):
        return "Harian"
    if re.search(r"organisasi|organization|org|hima|ukm|bem|panitia", v):
        return "Organisasi"
    return "Kuliah" if str(course or "").strip() else "Lainnya"  # baris lama: ada mata kuliah = tugas kuliah


# ---------- Tugas ----------
@dataclass
class Task:
    id: str
    name: str
    chat_id: str
    status: str
    created_at: datetime | None
    due: datetime | None
    category: str
    course: str
    effort: str
    completed_at: datetime | None
    planned_on: str  # 'yyyy-mm-dd' atau ''
    reminded: str

    @property
    def done(self) -> bool:
        return self.status == "Completed"

    @property
    def hours_left(self) -> float | None:
        return None if not self.due else (self.due - now()).total_seconds() / 3600

    @property
    def flag(self) -> str:
        """🔴 lewat · 🟠 <24 jam · 🟡 <3 hari · 🟢 santai · 📌 tanpa deadline"""
        h = self.hours_left
        if h is None:
            return "📌"
        return "🔴" if h < 0 else "🟠" if h <= 24 else "🟡" if h <= 72 else "🟢"


def to_task(row: dict) -> Task:
    planned = parse_date(row.get("Planned On"))
    return Task(
        id=str(row.get("Task ID", "")).strip(),
        name=str(row.get("Task", "")).strip(),
        chat_id=str(row.get("Chat ID", "")).strip(),
        status=str(row.get("Status", "")).strip(),
        created_at=parse_date(row.get("Created At")),
        due=parse_date(row.get("Due Dates")),
        category=to_category(row.get("Category"), row.get("Course")),
        course=str(row.get("Course", "")).strip(),
        effort=str(row.get("Effort", "")).strip().lower(),
        completed_at=parse_date(row.get("Completed At")),
        planned_on=planned.strftime("%Y-%m-%d") if planned else "",
        reminded=str(row.get("Reminded", "")).strip(),
    )


def tasks_for(rows: list[dict], chat_id: str) -> list[Task]:
    return [t for t in map(to_task, rows) if t.chat_id == str(chat_id) and t.name]


def by_due(t: Task):
    return t.due or datetime.max.replace(tzinfo=TZ)


def pending(tasks: list[Task]) -> list[Task]:
    return sorted([t for t in tasks if not t.done], key=by_due)


def new_task_id() -> str:
    """ID pendek huruf kecil + angka, supaya bisa dipakai di perintah Telegram /done_<id>."""
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
    n = int(now().timestamp() * 1000)
    out = ""
    while n:
        n, r = divmod(n, 36)
        out = alphabet[r] + out
    return out + "".join(random.choice(alphabet) for _ in range(2))


# ---------- Rencana hari ini (sama dengan /hariini dan rencana pagi) ----------
def pick_plan(pend: list[Task]) -> list[Task]:
    """Aturan 'waktu mulai paling lambat' = deadline dikurangi waktu pengerjaan
    (besar = 2 hari, sedang = 1 hari, kecil = 0). Yang sudah lewat deadline selalu duluan.
    Hanya tugas dengan deadline 7 hari ke depan. Maksimal 3 tugas."""
    limit = now() + timedelta(days=7)
    soon = [t for t in pend if t.due and t.due <= limit and not t.done]

    def key(t: Task):
        if t.due < now():
            return (0, t.due)
        return (1, t.due - timedelta(hours=NEED_HOURS.get(t.effort, 24)))

    return sorted(soon, key=key)[:3]


def today_str() -> str:
    return now().strftime("%Y-%m-%d")


def today_plan(tasks: list[Task]) -> list[Task]:
    return [t for t in tasks if t.planned_on == today_str()]


# ---------- Streak & minggu padat ----------
def streak(tasks: list[Task], include_today: bool = False) -> int:
    """Berapa hari berturut-turut (sampai hari ini) ada tugas yang diselesaikan."""
    days = {t.completed_at.date() for t in tasks if t.done and t.completed_at}
    if include_today:
        days.add(now().date())
    n, day = 0, now().date()
    while day in days:
        n += 1
        day -= timedelta(days=1)
    return n


def find_crunch(pend: list[Task]) -> str:
    """Peringatan kalau ada 3+ deadline dalam 3 hari (dalam 7 hari ke depan)."""
    start, limit = now(), now() + timedelta(days=7)
    soon = sorted([t for t in pend if t.due and start <= t.due <= limit], key=by_due)
    best: list[Task] = []
    for t in soon:
        day0 = t.due.replace(hour=0, minute=0, second=0, microsecond=0)
        group = [x for x in soon if day0 <= x.due < day0 + timedelta(days=3)]
        if len(group) > len(best):
            best = group
    if len(best) < 3:
        return ""
    a, b = best[0].due, best[-1].due
    return (f"⚠️ **Minggu padat:** {len(best)} deadline antara "
            f"{HARI_PENDEK[a.weekday()]} {a.day} {BULAN[a.month-1]} – {HARI_PENDEK[b.weekday()]} {b.day} {BULAN[b.month-1]}. "
            "Cicil dari sekarang ya.")


# ---------- Apresiasi saat tugas selesai ----------
def reward(task: Task, tasks: list[Task]) -> dict:
    """Pesan apresiasi saat `task` ditandai selesai (dihitung SEBELUM sheet diperbarui).
    Mengembalikan {'title', 'lines', 'all_planned_done'}."""
    lines = []
    n = now()
    if task.due and n < task.due:
        days = int((task.due - n).total_seconds() // 86400)
        lines.append(f"🚀 Selesai **{days} hari** sebelum deadline!" if days >= 1 else "⏱️ Tepat waktu!")
    elif task.due:
        lines.append("👍 Sedikit lewat deadline, tapi tetap selesai. Itu yang penting!")

    all_done = False
    plan = today_plan(tasks)
    if task.planned_on == today_str() and plan:
        done_count = sum(1 for t in plan if t.done) + 1
        left = [t.name for t in plan if not t.done and t.id != task.id]
        if done_count >= len(plan):
            all_done = True
            lines.append(f"🏆 **LUAR BIASA! Semua rencana hari ini selesai ({done_count}/{len(plan)})!**")
        else:
            lines.append(f"🎯 Rencana hari ini: **{done_count}/{len(plan)} selesai!** Sisa: {', '.join(left)}")

    s = streak(tasks, include_today=True)
    if s >= 2:
        lines.append(f"🔥 Streak **{s} hari** berturut-turut menyelesaikan tugas!")

    rest = [t for t in pending(tasks) if t.id != task.id]
    lines.append(f"📋 Sisa {len(rest)} tugas · berikutnya: **{rest[0].name}** ({fmt_dt(rest[0].due)})"
                 if rest else "🎉 Semua tugas beres! Waktunya istirahat.")

    title = random.choice(["Mantap!", "Kerja bagus!", "Satu beban berkurang!", "Keren, lanjutkan!", "Yes, selesai!"])
    return {"title": f"✅ {title} **{task.name}** ditandai selesai.", "lines": lines, "all_planned_done": all_done}

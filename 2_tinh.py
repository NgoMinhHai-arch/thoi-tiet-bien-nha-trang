"""Bước 2: nạp CSV vào SQLite, chạy 2_ngay_dep.sql, ghi kết quả ra ket-qua/*.csv.

Chạy: python 2_tinh.py   (vài giây). Muốn tự viết SQL thì mở tệp bien.db bằng DB Browser for SQLite.
"""
import csv, sqlite3, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")     # để in được tiếng Việt ở mọi cửa sổ lệnh

GOC = Path(__file__).parent
(GOC / "bien.db").unlink(missing_ok=True)
db = sqlite3.connect(GOC / "bien.db")

BANG = {
    "mua":  ("mua_tram.csv",  "ngay TEXT PRIMARY KEY, mua_mm REAL, co_hieu TEXT"),
    "gio":  ("thoi_tiet.csv", "luc TEXT PRIMARY KEY, gio_kmh REAL, nhiet_c REAL, mua_mo_hinh REAL"),
    "song": ("song.csv",      "luc TEXT PRIMARY KEY, song_m REAL"),
}
for ten, (tep, cot) in BANG.items():
    db.execute(f"CREATE TABLE {ten} ({cot})")
    with open(GOC / "du-lieu" / tep, encoding="utf-8") as f:
        dong = [[o if o != "" else None for o in d] for d in csv.reader(f)][1:]
    db.executemany(f"INSERT INTO {ten} VALUES ({','.join('?' * len(dong[0]))})", dong)
    print(f"{ten}: {len(dong):,} dòng")

db.executescript((GOC / "2_ngay_dep.sql").read_text(encoding="utf-8"))
db.commit()

(GOC / "ket-qua").mkdir(exist_ok=True)
for ten in ["theo_thang", "theo_thang_nam", "thu_tieu_chuan", "tram_va_mo_hinh"]:
    kq = db.execute(f"SELECT * FROM {ten}")
    with open(GOC / "ket-qua" / f"{ten}.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([[c[0] for c in kq.description], *kq])

for thang, dep in db.execute("SELECT thang, phan_tram_dep FROM theo_thang"):
    print(f"Tháng {thang:>2}: {dep:5.1f}%  {'█' * round(dep / 4)}")

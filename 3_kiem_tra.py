"""Bước 3: thử làm đổ kết luận "tháng 6 đẹp nhất" bằng 5 cách. Ghi ra ket-qua/kiem_tra.json.

Chạy: python 3_kiem_tra.py   (cần chạy bước 1 và 2 trước, có mạng)
"""
import json, random, sqlite3, urllib.request
from pathlib import Path

GOC = Path(__file__).parent
db = sqlite3.connect(GOC / "bien.db")
kq = {}


def ty_le_dep(dieu_kien):
    sql = f"SELECT ROUND(100.0 * AVG(dep), 1) FROM cham WHERE {dieu_kien} GROUP BY thang ORDER BY thang"
    return [d[0] for d in db.execute(sql)]


# 1) Đổi tiêu chuẩn: tháng 6 đứng thứ mấy trong 36 cách?
hang = [d[0] for d in db.execute("""
    SELECT hang FROM (SELECT thang, RANK() OVER (PARTITION BY mua_duoi_mm, gio_duoi_kmh, song_duoi_m
                                                 ORDER BY phan_tram_dep DESC) AS hang FROM thu_tieu_chuan)
    WHERE thang = 6""")]
kq["doi_tieu_chuan"] = {"so_cach": len(hang), "thang_6_dung_dau": hang.count(1), "thang_6_trong_top_3": sum(h <= 3 for h in hang)}

# 2) Cắt đôi 30 năm.
kq["nua_dau_1995_2009"] = ty_le_dep("nam < 2010")
kq["nua_sau_2010_2024"] = ty_le_dep("nam >= 2010")

# 3) Bỏ những ngày trạm không gửi số mưa (cờ I, đang được tính là không mưa).
kq["so_ngay"], kq["so_ngay_co_I"] = db.execute("SELECT COUNT(*), SUM(co_hieu = 'I') FROM ngay").fetchone()
kq["bo_ngay_co_I"] = ty_le_dep("co_hieu <> 'I'")

# 4) Bốc lại 30 năm một cách ngẫu nhiên, 5.000 lần (bootstrap): tháng 6 còn đứng đầu bao nhiêu lần?
dem = {(n, t): (d, s) for n, t, d, s in db.execute("SELECT nam, thang, SUM(dep), COUNT(*) FROM cham GROUP BY nam, thang")}
random.seed(6)
nhat = 0
for _ in range(5000):
    cac_nam = random.choices(range(1995, 2025), k=30)
    ty_le = []
    for t in range(1, 13):
        o = [dem.get((n, t), (0, 0)) for n in cac_nam]
        ty_le.append(sum(x[0] for x in o) / sum(x[1] for x in o))
    nhat += ty_le[5] == max(ty_le)
kq["boc_lai_thang_6_dung_dau_phan_tram"] = round(nhat / 50)

# 5) Thay gió và sóng bằng nguồn khác, chi tiết hơn (gió ECMWF 9 km, sóng MeteoFrance 8 km), chỉ có 2022-2024.
NGAY = "&timezone=Asia%2FHo_Chi_Minh&start_date=2022-01-01&end_date=2024-12-31"
def cao_nhat_ban_ngay(url, cot):
    gio = json.load(urllib.request.urlopen(url + NGAY, timeout=60))["hourly"]
    ra = {}
    for luc, so in zip(gio["time"], gio[cot]):
        if so is not None and "07" <= luc[11:13] <= "18":
            ra[luc[:10]] = max(ra.get(luc[:10], 0), so)
    return ra
gio2 = cao_nhat_ban_ngay("https://archive-api.open-meteo.com/v1/archive?latitude=12.24&longitude=109.22&cell_selection=nearest&models=ecmwf_ifs&hourly=wind_speed_10m", "wind_speed_10m")
song2 = cao_nhat_ban_ngay("https://marine-api.open-meteo.com/v1/marine?latitude=12.24&longitude=109.25&models=meteofrance_wave&hourly=wave_height", "wave_height")
cu, moi, em_cu, em_moi = ([[] for _ in range(12)] for _ in range(4))
for ngay, t, mua, dep, em in db.execute("SELECT ngay, thang, mua_mm, dep, song_em FROM cham WHERE nam >= 2022"):
    if ngay in gio2 and ngay in song2:
        cu[t - 1].append(dep)
        moi[t - 1].append(mua < 1 and gio2[ngay] < 20 and song2[ngay] < 1.25)
        em_cu[t - 1].append(em)
        em_moi[t - 1].append(song2[ngay] < 1.25)
pt = lambda bang: [round(100 * sum(o) / len(o)) for o in bang]
kq["nguon_thu_hai_2022_2024"] = {"dep_nguon_chinh": pt(cu), "dep_nguon_thu_hai": pt(moi), "song_em_nguon_chinh": pt(em_cu), "song_em_nguon_thu_hai": pt(em_moi)}

(GOC / "ket-qua" / "kiem_tra.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(kq, ensure_ascii=False, indent=None))

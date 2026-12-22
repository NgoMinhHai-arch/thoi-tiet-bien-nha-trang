"""Bước 1: tải dữ liệu công khai về biển Nha Trang, 30 năm 1995-2024. Không cần khóa hay tài khoản.

Kết quả trong thư mục du-lieu/:
  mua_tram.csv   mưa mỗi ngày, đo thật tại trạm khí tượng Nha Trang (NOAA, trạm 48877)
  thoi_tiet.csv  gió và nhiệt độ từng giờ, sát bờ biển (mô hình ERA5, lấy qua Open-Meteo)
  song.csv       sóng từng giờ, ngoài khơi (mô hình ERA5-Ocean, lấy qua Open-Meteo)

Chạy: python 1_tai_du_lieu.py   (khoảng 1 phút)
"""
import csv, io, json, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

THU_MUC = Path(__file__).parent / "du-lieu"
NAM_DAU, NAM_CUOI = 1995, 2024

TRAM = "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/{nam}/48877099999.csv"
THOI_TIET = ("https://archive-api.open-meteo.com/v1/archive?latitude=12.25&longitude=109.25"
             "&cell_selection=nearest&models=era5&timezone=Asia%2FHo_Chi_Minh"
             "&hourly=wind_speed_10m,temperature_2m,precipitation")
SONG = ("https://marine-api.open-meteo.com/v1/marine?latitude=12.25&longitude=109.5"
        "&models=era5_ocean&timezone=Asia%2FHo_Chi_Minh&hourly=wave_height")


def tai(url):
    for lan in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as tra_loi:
                return tra_loi.read().decode("utf-8")
        except urllib.error.HTTPError as loi:
            if loi.code != 429:      # 429 = gọi quá nhanh, nghỉ rồi thử lại
                raise
            time.sleep(60)
    raise SystemExit("Máy chủ vẫn từ chối, thử lại sau.")


def tai_mua_tram():
    cac_nam = range(NAM_DAU, NAM_CUOI + 1)
    with ThreadPoolExecutor(5) as nhom:      # tải 5 năm cùng lúc cho nhanh
        cac_tep = list(nhom.map(lambda nam: tai(TRAM.format(nam=nam)), cac_nam))
    with open(THU_MUC / "mua_tram.csv", "w", newline="", encoding="utf-8") as tep:
        ghi = csv.writer(tep)
        ghi.writerow(["ngay", "mua_mm", "co_hieu"])
        for noi_dung in cac_tep:
            for dong in csv.DictReader(io.StringIO(noi_dung)):
                inch = float(dong["PRCP"])
                mua = "" if inch > 99 else round(inch * 25.4, 1)   # 99.99 = thiếu số; 1 inch = 25,4 mm
                ghi.writerow([dong["DATE"], mua, dong["PRCP_ATTRIBUTES"].strip()])
    print("xong mua_tram.csv")


def tai_theo_gio(url, ten_tep):
    with open(THU_MUC / ten_tep, "w", newline="", encoding="utf-8") as tep:
        ghi = csv.writer(tep)
        for nam in range(NAM_DAU, NAM_CUOI + 1, 5):
            gio = json.loads(tai(f"{url}&start_date={nam}-01-01&end_date={nam + 4}-12-31"))["hourly"]
            if nam == NAM_DAU:
                ghi.writerow(gio)
            ghi.writerows(zip(*gio.values()))
    print("xong", ten_tep)


THU_MUC.mkdir(exist_ok=True)
tai_mua_tram()
tai_theo_gio(THOI_TIET, "thoi_tiet.csv")
tai_theo_gio(SONG, "song.csv")

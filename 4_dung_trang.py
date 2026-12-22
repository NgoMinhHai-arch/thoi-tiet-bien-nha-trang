"""Bước 4: điền số từ ket-qua/ vào trang/mau.html rồi ghi sang thư mục web.

Chạy: python 4_dung_trang.py "C:/duong-dan/portfolio/public"
"""
import csv, json, shutil, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")     # để in được tiếng Việt ở mọi cửa sổ lệnh

GOC = Path(__file__).parent
WEB = Path(sys.argv[1])
TEN = "di-bien-nha-trang-thang-nao-dep-nhat.html"
MA_NGUON = "https://github.com/NgoMinhHai-arch/thoi-tiet-bien-nha-trang"
SO_NGAY = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def doc(ten):
    with open(GOC / "ket-qua" / f"{ten}.csv", encoding="utf-8-sig") as f:
        return [{k: float(v) for k, v in d.items()} for d in csv.DictReader(f)]


thang, thu, doi = doc("theo_thang"), doc("thu_tieu_chuan"), doc("tram_va_mo_hinh")
t6_nam = [d["phan_tram_dep"] for d in doc("theo_thang_nam") if d["thang"] == 6]
kt = json.loads((GOC / "ket-qua" / "kiem_tra.json").read_text(encoding="utf-8"))
n2 = kt["nguon_thu_hai_2022_2024"]

pt = lambda x: f"{int(x + 0.5)}%"     # làm tròn 0,5 lên, giống bien.js
cot = lambda ten: [d[ten] for d in thang]
dep, kho, gio, song = cot("phan_tram_dep"), cot("phan_tram_kho"), cot("phan_tram_gio_nhe"), cot("phan_tram_song_em")
so_ngay = lambda t: int(dep[t - 1] * SO_NGAY[t - 1] / 100 + 0.5)
assert max(dep) == dep[5] and min(dep) == dep[11], "Kết luận đã đổi, phải viết lại lời văn!"


def nen(p):
    """Ô bảng: càng nhiều ngày đạt càng đậm (một màu xanh)."""
    k = 0.52 * p / 100
    return "#" + "".join(f"{round(a + (b - a) * k):02x}" for a, b in zip((250, 249, 245), (48, 69, 237)))


o = lambda p: f'<td style="background:{nen(p)}">{pt(p)}</td>'
dien = {
    "TIEU_DE": "Đi biển Nha Trang tháng nào đẹp nhất? Số liệu 30 năm",
    "MO_TA": f"Đếm ngày khô, ít gió, êm sóng ở Nha Trang suốt 1995–2024: tháng 6 đẹp nhất ({pt(dep[5])} số ngày), tháng 12 thấp nhất ({pt(dep[11])}). Xem từng tháng và cách tính.",
    "URL": f"https://minh-hai-portfolio-ashen.vercel.app/case-studies/{TEN}",
    "NGAY_T6": so_ngay(6), "NGAY_T12": so_ngay(12),
    "COT": "".join(
        f'<button type="button" class="cot{" tot" if max(dep) - p <= 10 else ""}" style="--p:{p}" aria-pressed="{"true" if i == 5 else "false"}" aria-label="Tháng {i + 1}: {pt(p)} số ngày đẹp"><b>{pt(p)}</b><i></i><span>T{i + 1}</span></button>'
        for i, p in enumerate(dep)),
    "DOC_SO": f"<b>Tháng 6</b><div>Ngày đẹp mỗi tháng<strong>{so_ngay(6)} ngày</strong></div><div>Ngày khô<strong>{pt(kho[5])}</strong></div><div>Ngày gió nhẹ<strong>{pt(gio[5])}</strong></div><div>Ngày êm sóng<strong>{pt(song[5])}</strong></div>",
    "SO_NGAY": f'{kt["so_ngay"]:,}'.replace(",", "."),
    "KHO_T2": pt(kho[1]), "SONG_T2": pt(song[1]), "DEP_T2": pt(dep[1]), "DEP_T6": pt(dep[5]),
    "BANG": "".join(
        f'<tr><td>Tháng {i + 1}</td>{o(kho[i])}{o(gio[i])}{o(song[i])}<td class="dep" style="background:{nen(dep[i])}">{pt(dep[i])}</td><td>{str(d["nhiet_cao_nhat_tb"]).replace(".", ",")}°C</td></tr>'
        for i, d in enumerate(thang)),
    "LINK_MA_NGUON": f'Toàn bộ mã và bảng kết quả: <a href="{MA_NGUON}">thoi-tiet-bien-nha-trang trên GitHub</a>.',
    "KHO_TRAM_T7": pt(doi[6]["kho_theo_tram"]), "KHO_MH_T7": pt(doi[6]["kho_theo_mo_hinh"]),
    "SO_DOI": "".join(
        f'<tr><td>T{i + 1}</td><td><div class="duong" style="--a:{d["kho_theo_mo_hinh"]}%;--b:{d["kho_theo_tram"]}%" aria-hidden="true"><i class="diem mh" style="left:{d["kho_theo_mo_hinh"]}%"></i><i class="diem" style="left:{d["kho_theo_tram"]}%"></i></div></td><td>{pt(d["kho_theo_tram"])}</td><td>{pt(d["kho_theo_mo_hinh"])}</td></tr>'
        for i, d in enumerate(doi)),
    "DEP_MH_T6": pt(doi[5]["dep_neu_dung_mua_mo_hinh"]),
    "SO_CACH": kt["doi_tieu_chuan"]["so_cach"], "DUNG_DAU": kt["doi_tieu_chuan"]["thang_6_dung_dau"],
    "BOC_LAI": kt["boc_lai_thang_6_dung_dau_phan_tram"],
    "NUA_DAU": pt(kt["nua_dau_1995_2009"][5]), "NUA_SAU": pt(kt["nua_sau_2010_2024"][5]),
    "N2_T6": n2["dep_nguon_thu_hai"][5], "N2_T12": n2["dep_nguon_thu_hai"][11],
    "N1_T4": n2["dep_nguon_chinh"][3], "N2_T4": n2["dep_nguon_thu_hai"][3],
    "EM1_T12": n2["song_em_nguon_chinh"][11], "EM2_T12": n2["song_em_nguon_thu_hai"][11],
    "T6_TE_NHAT": pt(min(t6_nam)),
    "PT_CO_I": round(100 * kt["so_ngay_co_I"] / kt["so_ngay"]), "BO_I_T6": pt(kt["bo_ngay_co_I"][5]),
}

g = lambda x: f"{x:g}"
goi = {"so_ngay": SO_NGAY, "dep": {}, "mua": {}, "gio": {}, "song": {}}
for d in thu:
    a, b, c = g(d["mua_duoi_mm"]), g(d["gio_duoi_kmh"]), g(d["song_duoi_m"])
    goi["dep"].setdefault(f"{a}|{b}|{c}", []).append(d["phan_tram_dep"])
    if (b, c) == ("20", "1.25"): goi["mua"].setdefault(a, []).append(d["phan_tram_kho"])
    if (a, c) == ("1", "1.25"):  goi["gio"].setdefault(b, []).append(d["phan_tram_gio_nhe"])
    if (a, b) == ("1", "20"):    goi["song"].setdefault(c, []).append(d["phan_tram_song_em"])
dien["JSON"] = json.dumps(goi, separators=(",", ":"))

trang = (GOC / "trang" / "mau.html").read_text(encoding="utf-8")
for k, v in dien.items():
    trang = trang.replace("{{" + k + "}}", str(v))
assert "{{" not in trang, "Còn chỗ chưa điền số"
(WEB / "case-studies" / TEN).write_text(trang, encoding="utf-8", newline="\n")
for tep in ("bien.css", "bien.js"):
    shutil.copy(GOC / "trang" / tep, WEB / tep)
print("Đã ghi", WEB / "case-studies" / TEN)

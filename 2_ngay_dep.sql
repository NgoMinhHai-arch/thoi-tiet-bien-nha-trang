-- Bước 2: đếm "ngày đẹp để tắm biển" của từng tháng.
-- Đầu vào: 3 bảng do 2_tinh.py nạp từ CSV
--   mua (ngay, mua_mm, co_hieu)      mỗi dòng 1 ngày, đo tại trạm Nha Trang
--   gio (luc, gio_kmh, nhiet_c, mua_mo_hinh)   mỗi dòng 1 giờ, luc dạng 2024-12-31T23:00
--   song (luc, song_m)               mỗi dòng 1 giờ

CREATE INDEX gio_theo_ngay ON gio (substr(luc, 1, 10));

-- 1) Gộp từ giờ thành ngày. Chỉ xét 7h-18h vì buổi tối không ai tắm biển.
CREATE TABLE ngay AS
SELECT m.ngay,
       CAST(substr(m.ngay, 1, 4) AS INTEGER) AS nam,
       CAST(substr(m.ngay, 6, 2) AS INTEGER) AS thang,
       m.mua_mm,
       m.co_hieu,
       MAX(g.gio_kmh) AS gio_max,
       MAX(s.song_m)  AS song_max,
       MAX(g.nhiet_c) AS nhiet_max
FROM mua m
JOIN gio g  ON substr(g.luc, 1, 10) = m.ngay AND substr(g.luc, 12, 2) BETWEEN '07' AND '18'
JOIN song s ON s.luc = g.luc
WHERE m.mua_mm IS NOT NULL
GROUP BY m.ngay;

-- 2) Chấm từng ngày theo 3 điều kiện. Mốc lấy từ thang đo quốc tế:
--    khô:  mưa dưới 1 mm           (Tổ chức Khí tượng Thế giới tính "ngày mưa" từ 1 mm)
--    gió:  mạnh nhất dưới 20 km/h  (cấp Beaufort 3 trở xuống)
--    sóng: cao nhất dưới 1,25 m    (cấp Douglas 3 trở xuống, "biển hơi động")
CREATE TABLE cham AS
SELECT *,
       mua_mm   < 1    AS kho,
       gio_max  < 20   AS gio_nhe,
       song_max < 1.25 AS song_em,
       mua_mm < 1 AND gio_max < 20 AND song_max < 1.25 AS dep
FROM ngay;

-- 3) Kết quả chính: mỗi tháng một dòng.
CREATE TABLE theo_thang AS
SELECT thang,
       COUNT(*)                       AS so_ngay_co_so_lieu,
       ROUND(100.0 * AVG(kho), 1)     AS phan_tram_kho,
       ROUND(100.0 * AVG(gio_nhe), 1) AS phan_tram_gio_nhe,
       ROUND(100.0 * AVG(song_em), 1) AS phan_tram_song_em,
       ROUND(100.0 * AVG(dep), 1)     AS phan_tram_dep,
       ROUND(AVG(nhiet_max), 1)       AS nhiet_cao_nhat_tb,
       ROUND(AVG(mua_mm) * CASE WHEN thang = 2 THEN 28.25 WHEN thang IN (4, 6, 9, 11) THEN 30 ELSE 31 END, 0) AS mua_mm_moi_thang
FROM cham
GROUP BY thang;

-- 4) Từng tháng của từng năm, để xem năm nào cũng vậy hay chỉ hên xui.
--    Bỏ những tháng thiếu quá nhiều ngày (dưới 25 ngày có số liệu).
CREATE TABLE theo_thang_nam AS
SELECT nam, thang, COUNT(*) AS so_ngay_co_so_lieu, ROUND(100.0 * AVG(dep), 1) AS phan_tram_dep
FROM cham
GROUP BY nam, thang
HAVING COUNT(*) >= 25;

-- 5) Thử đổi tiêu chuẩn: khó tính hơn hoặc dễ tính hơn thì thứ hạng có đổi không? 4 x 3 x 3 = 36 cách.
CREATE TABLE thu_tieu_chuan AS
WITH mua_duoi(a) AS (VALUES (0.1), (1), (3), (5)),
     gio_duoi(b) AS (VALUES (15), (20), (25)),
     song_duoi(c) AS (VALUES (1), (1.25), (1.5))
SELECT a AS mua_duoi_mm, b AS gio_duoi_kmh, c AS song_duoi_m, thang,
       ROUND(100.0 * AVG(mua_mm < a AND gio_max < b AND song_max < c), 1) AS phan_tram_dep,
       ROUND(100.0 * AVG(mua_mm < a), 1)   AS phan_tram_kho,
       ROUND(100.0 * AVG(gio_max < b), 1)  AS phan_tram_gio_nhe,
       ROUND(100.0 * AVG(song_max < c), 1) AS phan_tram_song_em
FROM ngay, mua_duoi, gio_duoi, song_duoi
GROUP BY a, b, c, thang;

-- 6) Mưa đo tại trạm so với mưa do mô hình ước lượng, cùng những ngày đó, tính trọn 24 giờ.
CREATE TABLE tram_va_mo_hinh AS
WITH mo_hinh AS (SELECT substr(luc, 1, 10) AS ngay, SUM(mua_mo_hinh) AS mm FROM gio GROUP BY 1)
SELECT n.thang,
       ROUND(100.0 * AVG(n.mua_mm < 1), 1) AS kho_theo_tram,
       ROUND(100.0 * AVG(h.mm < 1), 1)     AS kho_theo_mo_hinh,
       ROUND(100.0 * AVG(h.mm < 1 AND n.gio_max < 20 AND n.song_max < 1.25), 1) AS dep_neu_dung_mua_mo_hinh
FROM ngay n JOIN mo_hinh h USING (ngay)
GROUP BY n.thang;

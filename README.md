# Đi biển Nha Trang tháng nào đẹp nhất?

Đếm số ngày vừa khô, vừa ít gió, vừa êm sóng ở Nha Trang trong 30 năm (1995–2024).

**Kết quả:** tháng 6 đẹp nhất, 84% số ngày (khoảng 25 ngày). Tháng 4 đến tháng 8 đều tốt, từ 75% trở lên. Tháng 12 thấp nhất, 11%.

## Chạy lại từ đầu

Chỉ cần Python 3, không phải cài thêm gì.

```
python 1_tai_du_lieu.py    # tải dữ liệu vào du-lieu/ (cần mạng)
python 2_tinh.py           # nạp vào SQLite, chạy 2_ngay_dep.sql, ghi ket-qua/
python 3_kiem_tra.py       # thử làm đổ kết luận (cần mạng)
python 4_dung_trang.py "đường-dẫn/portfolio/public"    # điền số vào trang web
```

Dữ liệu đã có sẵn trong `du-lieu/`, nên có thể chạy thẳng bước 2. Phần đáng đọc nhất là [2_ngay_dep.sql](2_ngay_dep.sql).

## Giải thích trong một phút

1. Một ngày được tính là đẹp khi đạt cả ba: mưa cả ngày dưới 1 mm, gió mạnh nhất từ 7h đến 18h dưới 20 km/h, sóng cao nhất từ 7h đến 18h dưới 1,25 m.
2. SQL gộp dữ liệu từng giờ thành từng ngày, chấm mỗi ngày đạt hay không, rồi lấy tỷ lệ theo tháng.
3. Ban đầu dùng mưa của mô hình ERA5 thì tháng 4 đứng đầu. Đối chiếu với trạm đo Nha Trang mới thấy mô hình báo mưa quá nhiều ngày, nên đổi sang mưa đo tại trạm.
4. Thử 36 cách đặt tiêu chuẩn, tháng 6 đứng đầu 25 lần và luôn nằm trong ba tháng đẹp nhất. Tháng 6 chỉ hơn tháng 4, 5, 7 khoảng 4 đến 6 điểm phần trăm.

## Giới hạn

- Gió và sóng là số của mô hình, không phải số đo. Sóng lấy ở ngoài khơi, trong vịnh thường êm hơn.
- Mưa tính trọn 24 giờ, nên ngày nắng mà tối mưa vẫn bị loại.
- 14% số ngày trạm không gửi số mưa và được tính là không mưa. Bỏ các ngày đó, tháng 6 vẫn đứng đầu.
- Đây là thống kê quá khứ, không phải dự báo.

## Nguồn dữ liệu

- Mưa: [NOAA Global Surface Summary of the Day](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C00516), trạm 48877 Nha Trang.
- Gió, nhiệt độ, sóng: [Weather data by Open-Meteo.com](https://open-meteo.com/), giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), lấy từ ERA5 và ERA5-Ocean. Generated using Copernicus Climate Change Service information 2026. Dữ liệu trong `ket-qua/` đã được gộp theo ngày và tháng.

Mã được viết cùng trợ lý AI.

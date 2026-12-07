# Demo Nguyễn Thành Đạt ngày 07/12/2026

Bộ cài `scripts/run.sql` tạo 23 bảng trên MySQL 8.4.13 trong một container thử riêng. SQLTools 0.28.6 dùng driver MySQL 0.6.7. Các ảnh bên dưới chụp giao diện đang chạy. [Giá trị đọc từ MySQL và SQLTools](ket_qua.json)

| Hình cần tập | Kết quả đã quan sát | Ảnh |
|---|---|---|
| 2.12–2.13, C.11–C.16 | Đọc riêng sau từng mốc được 0, 30.000, 45.000, 0, rồi 0 bản ghi. Bảng tổng hợp hiện đủ năm mốc. | [SQLTools T2](t2.png) |
| 2.14, C.17–C.23 | Ba câu INSERT, UPDATE, DELETE riêng biệt đều trả IMMUTABLE_DOCUMENT. Sau đó đơn vẫn có ba món và tổng 52.000. | [Ảnh lỗi tương ứng trong báo cáo](../sqltools_20261129/khoa_sua.png) |
| 2.23–2.25 | Ba dòng chi tiết, hàm trả 52.000 cho đơn mẫu và NULL cho mã thiếu. Danh mục có hai procedure và hai function. | [SQLTools hàm](ham.png) |
| 3.5, D.3–D.4 | Cùng mã đơn trên Chrome của cashier1 và trong SQLTools app. Sau khi sửa, DV01 × 1 và DV02 × 1 có tổng 27.000 đồng. | [Web](web_27000.png) · [SQLTools](sql_27000.png) |
| D.5 | Xóa DV02 rồi tiếp nhận đơn. MySQL ghi DaTiepNhan, còn DV01 × 1, tổng 15.000, web khóa nút sửa. | [Web sau tiếp nhận](web_khoa.png) |

Các ảnh trên dùng kết nối localhost. Minh chứng hai trình duyệt qua Tailscale có ngày và mã đơn riêng trong [lượt thử của nhóm](../../final_verification/tailscale_20261203/).

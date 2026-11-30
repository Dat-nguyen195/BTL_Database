# Runbook tổng duyệt BTL2 P1–2–3

Quy trình mặc định của buổi bảo vệ dùng MySQL trực tiếp trong VS Code. Người chuẩn bị thực hiện theo [hướng dẫn SQLTools từng bước](Huong_dan_demo_MySQL_SQLTools.md). Dùng một schema luyện tập cho SQLTools và web, riêng với database đang sử dụng.

## Trước buổi bảo vệ

1. Mở terminal trong thư mục chứa `scripts/`. Kiểm tra phiên bản MySQL. Cài schema mới bằng `scripts/run.sql`, kiểm tra 23 bảng rồi dùng `database/00_bootstrap/01_vscode_accounts.sql` để cấp quyền riêng cho web và lab.
2. Nếu đã có database BTL2 từ trước, thử bản sao bằng `database/migrations/01_p3_upgrade.sql` trong mysql CLI. Xác nhận cột và procedure mới, dữ liệu cũ, rồi kiểm tra lại sau lượt chạy thứ hai. Dùng schema cài mới nếu cần bộ seed P1–2 sạch.
3. Kiểm tra kết nối SQLTools bằng `database/demo/01_metadata.sql`. Chạy web một lần từ **Run and Debug → BTL2: Chạy web (schema đã cài)**, dùng `.env` theo schema vừa cài. URL mặc định http://127.0.0.1:5000. Tài khoản web seed `admin` / `MatKhau123!`.
4. Chạy bộ test theo [tests/README.md](../../tests/README.md), dùng MySQL thử riêng có quyền tạo database/user tạm. Kiểm tra Python đã cài `requirements-dev.lock`, mysql client và Chrome/Chromium. Xem [nghiệm thu](nghiem_thu_local.md) và [minh chứng](../../evidence/README.md).

## Khi trình bày

- Phần 1–2: mở `database/demo/` và `database/05_queries/`. Trình bày theo thứ tự trong bảng mục 4 của hướng dẫn. Trong SQLTools, chạy SELECT/CALL và chọn riêng từng câu ghi dự kiến báo lỗi. Với T1/T2 đúng, chọn trọn giao dịch đến cả SELECT sau ROLLBACK và chạy một lượt trên cùng kết nối lab. Dùng mysql CLI khi driver không chạy được nguyên khối hoặc tệp cài có DELIMITER.
- **A – Nguyễn Minh Đạt (2410694)** trình bày quản lý khu vực, thêm/sửa/xóa và thử xóa KV01 có phụ thuộc.
- **B – Nguyễn Thành Đạt (2410709)** mở màn hình chi tiết đơn. Thực hiện ba thao tác dòng đơn và đọc lại cả đầu đơn lẫn chi tiết sau từng thao tác.
- **C – Nguyễn Phúc Bảo Đạt (2410696)** chọn 20–22/10/2026 và so cả năm cột với CALL trong `database/demo/09_web_doi_chieu.sql`.
- Nếu minh họa thêm, chọn luồng phiên/biên lai, ví/tiếp nhận/thanh toán hoặc ghi sổ phiếu kho. Kịch bản tự động tương ứng trong `tests/e2e/`.

## Lối khởi động nhanh có sẵn

Với máy cần thử ứng dụng theo quy trình cũ, `scripts/start_backend_demo.py` tự chuẩn bị Docker, `.env` và seed trên database mới. Hướng này vẫn dùng được cho demo web. Với bài trình bày Phần 1–2, dùng quy trình SQL phía trên để thấy rõ các bước cài và thực thi.

## Checklist từng máy trước buổi học

Mỗi thành viên lưu một bản ghi gồm họ tên, tên máy, ngày chạy và kết quả từng bước.

1. So SHA-256 của ZIP và PDF với `dist/SHA256SUMS` ở bản phát hành. Sau giải nén, chạy `sha256sum -c MANIFEST.sha256` tại thư mục có README. Trên PowerShell dùng `Get-FileHash -Algorithm SHA256` để đối chiếu ZIP và PDF.
2. Cài trước bằng mysql CLI trên MySQL luyện tập của máy. Kiểm tra đúng host/port thực tế trong SQLTools và `.env` của Flask. Chạy `SELECT VERSION(), DATABASE(), CURRENT_USER();` từ runtime và lab. Cả hai phải đọc `quan_net_btl2_vscode`.
3. Lưu kết quả 23 bảng, 36 CHECK, biên lai BL_P12_01 ở trạng thái DaThanhToan và ba dòng DH_P12_01 có tổng 52.000 đồng.
4. Chạy A thêm/sửa/xóa một khu thử, B thêm/sửa/xóa một dòng (15.000 → 39.000 → 27.000 → 15.000), C đọc doanh thu 20–22/10 (67.000, 50.000, 0). So với [SQL cùng schema](../../database/demo/09_web_doi_chieu.sql); lưu ảnh hoặc log đã che mật khẩu.

Đối chiếu đủ năm bản ghi của Nguyễn Thành Đạt, Nguyễn Minh Đạt, Nguyễn Phúc Bảo Đạt, Nguyễn Hữu Tây và Trần Tiến Thành trước khi xác nhận cả nhóm dùng cùng phiên bản.

Các luồng đã chạy và trang PDF mới tại [nghiệm thu ngày 29/11](nghiem_thu_local.md). B tự mở đơn vừa tạo. Khi mở lại, bấm Chi tiết đơn dịch vụ, chọn mã rồi Đọc đơn. Sau tiếp nhận, các nút sửa bị khóa và có lý do.

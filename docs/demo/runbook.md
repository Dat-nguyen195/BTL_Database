# Runbook tổng duyệt BTL2 P1–2–3

Quy trình mặc định của buổi bảo vệ dùng MySQL trực tiếp trong VS Code. Người chuẩn bị thực hiện theo [hướng dẫn SQLTools từng bước](Huong_dan_demo_MySQL_SQLTools.md). Dùng một schema luyện tập cho SQLTools và web, riêng với database đang sử dụng.

## Trước buổi bảo vệ

1. Mở terminal trong thư mục chứa `scripts/`. Kiểm tra phiên bản MySQL. Cài schema mới bằng `scripts/run.sql`, kiểm tra 23 bảng rồi dùng `database/00_bootstrap/01_vscode_accounts.sql` để cấp quyền riêng cho web và lab.
2. Nếu đã có database BTL2 từ trước, thử bản sao bằng `database/migrations/01_p3_upgrade.sql` trong mysql CLI. Xác nhận cột và procedure mới, dữ liệu cũ, rồi kiểm tra lại sau lượt chạy thứ hai. Dùng schema cài mới nếu cần bộ seed P1–2 sạch.
3. Kiểm tra kết nối SQLTools bằng `database/demo/01_metadata.sql`. Chạy web một lần từ **Run and Debug → BTL2: Chạy web (schema đã cài)**, dùng `.env` theo schema vừa cài. URL mặc định http://127.0.0.1:5000. Tài khoản web seed `admin` / `MatKhau123!`.
4. Chạy bộ test theo [tests/README.md](../../tests/README.md), dùng MySQL thử riêng có quyền tạo database/user tạm. Kiểm tra Python đã cài `requirements-dev.lock`, mysql client và Chrome/Chromium. Xem [nghiệm thu](nghiem_thu_local.md) và [minh chứng](../../evidence/README.md).

## Khi trình bày

- Phần 1–2: mở `database/demo/` và `database/05_queries/`. Trình bày theo thứ tự trong bảng mục 4 của hướng dẫn. SQLTools cho SELECT/CALL và DML chọn riêng, terminal cho hai khối giao dịch và DDL có DELIMITER.
- A: quản lý khu vực, thêm/sửa/xóa và chọn thử KV01 có phụ thuộc.
- B: mở màn hình chi tiết khác A. Thực hiện ba thao tác dòng đơn và đọc lại cả đầu đơn lẫn chi tiết sau từng thao tác.
- C: chọn 20–22/10/2026 và so cả năm cột với CALL trong `database/demo/09_web_doi_chieu.sql`.
- Nếu minh họa thêm, chọn luồng phiên/biên lai, ví/tiếp nhận/thanh toán hoặc ghi sổ phiếu kho. Kịch bản tự động tương ứng trong `tests/e2e/`.

## Lối khởi động nhanh có sẵn

Với máy cần thử ứng dụng theo quy trình cũ, `scripts/start_backend_demo.py` tự chuẩn bị Docker, `.env` và seed trên database mới. Hướng này vẫn dùng được cho demo web. Với bài trình bày Phần 1–2, dùng quy trình SQL phía trên để thấy rõ các bước cài và thực thi.

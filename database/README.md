# Cơ sở dữ liệu

MySQL 8.4.13/InnoDB; giữ 23 bảng nghiệp vụ từ BTL1. SQL nguồn được chia theo thứ tự công việc:

| Thư mục | Nội dung |
|---|---|
| `00_bootstrap/` | Khởi tạo database và cấu hình ký tự |
| `01_schema/` | 23 bảng, PK/UNIQUE/CHECK và cột sinh |
| `02_constraints/` | Khóa ngoại |
| `03_indexes/` | Chỉ mục cho các truy vấn vận hành |
| `04_seed/` | Danh mục/tài khoản demo và dữ liệu P1–2 |
| `05_queries/` | Truy vấn vận hành và tổng hợp Q-P12-01..05 |
| `06_procedures/` | Phiên, ví/đơn, kho, CRUD khu vực và báo cáo |
| `07_functions/` | Hàm nghiệp vụ và hai hàm P1–2 |
| `08_triggers/` | Trạng thái/lịch sử và tổng tiền đơn từ chi tiết |

## Cài mới và nâng cấp bằng mysql CLI

`scripts/run.sql` là bộ cài độc lập cho schema mới `quan_net_btl2_vscode`. Chạy trong mysql batch, không dùng `--force`. Thứ tự là schema → constraints → indexes → functions → procedures → triggers → seed. MySQL tự commit DDL. Seed chạy trong một giao dịch riêng và gồm đầy đủ dữ liệu P1–2. Cài xong sẽ trả về 23 bảng.

`00_bootstrap/01_vscode_accounts.sql` cấp quyền runtime và lab riêng cho schema đó. `migrations/01_p3_upgrade.sql` nâng cấp schema BTL2 chọn trước qua `--database`. Chạy lại được. Xem [hướng dẫn từng bước](../docs/demo/Huong_dan_demo_MySQL_SQLTools.md) để xác minh quyền và trạng thái khi gặp lỗi.

`demo/` chứa script trình bày theo rubric, gồm dữ liệu đọc trước/sau và ca sai chạy riêng. Nguồn năm truy vấn đặt tại `05_queries/`. Trên seed sạch, Q04 trả TK03 một ca/năm giờ và Q05 trả TK09 số dư 250.000đ.

Sau khi sửa SQL nguồn, chạy `python3 scripts/build_sql_bundles.py` từ gốc repo. Dùng `--check` để phát hiện chênh lệch trong bộ cài và migration. Python chỉ cần khi sinh lại bundle. Các file SQL đã sinh chạy trực tiếp bằng mysql client.

## Giao dịch và quyền

Service giữ ranh giới giao dịch; routine không tự COMMIT/ROLLBACK. Runtime chỉ SELECT/EXECUTE và INSERT các bảng nháp được cấp, không UPDATE ví/tồn trực tiếp. Mã định danh dùng ASCII/ascii_bin; dữ liệu Unicode utf8mb4; thời gian kết nối +07:00, READ COMMITTED.

Thiết kế chi tiết ở `docs/design/`; ca kiểm tra tại `tests/sql/`, `tests/integration/` và `tests/api/`. Minh chứng cuối tại `evidence/final_verification/` và `evidence/dbms/`.

API demo chưa bao gồm hủy/hoàn hoặc CRUD quản trị đầy đủ; không suy diễn rằng mọi thao tác SQL quản trị đều đã được bảo vệ/kiểm thử bởi API.

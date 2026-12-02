# Nghiệm thu web dùng chung ngày 02/12/2026

Chrome 158.0.8127.88, Flask từ cây làm việc, MySQL Community 8.0.46. Các ca tự động chạy trên schema và tài khoản test riêng. Phép xuất/khôi phục dùng hai tiến trình MySQL loopback cổng 14329 và 14330. Dữ liệu, tên và CCCD trong ca đều giả. Mốc giờ của ca trình duyệt được cố định để kiểm tra phí 15.000 đồng cho một giờ.

| Ca | Phạm vi | Điều kiện, thao tác và kết quả thực tế |
|---|---|---|
| A. Hội viên mới | **PASS** · Chrome, hai phiên độc lập và MySQL | Thu ngân tạo ví 0. Quản lý cũng tạo được hội viên qua web. Nạp 100.000 và mở máy. Hội viên đặt DV01 × 1, DV02 × 2. Đơn có 2 dòng giá 15.000 và 12.000. Thu ngân tiếp nhận. Hội viên trả 39.000 bằng ví, đúng một giao dịch, còn 61.000. Kết thúc phiên, thu giờ 15.000 bằng ví, còn 46.000 và máy AVAILABLE. [Mã đối chiếu](browser.json) |
| B. Khách vãng lai | **PASS** · Chrome và MySQL | Mở phiên trả trước 30.000, MaNguoiChoi NULL. Chọn máy đặt DV01 × 1, TaiMay liên kết đúng MaPhien. Tiếp nhận và thu riêng 15.000 tiền mặt. Sau một giờ biên lai nhận 30.000, phí 15.000, hoàn 15.000. Đơn không phát sinh giao dịch ví. [Mã đối chiếu](browser.json) |
| C. Thành viên và quyền | **PASS** · API, MySQL | Thu ngân và quản lý tạo được. Chuẩn hóa Unicode đăng nhập, tên trùng trả 409 và CCCD trùng trả 409 riêng. Lỗi ghi NGUOI_CHOI rollback TAI_KHOAN. Hội viên/pha chế bị chặn tạo/tìm. Hội viên bị chặn mở phiên hoặc đặt, đọc, thanh toán qua phiên/đơn người khác. Không có hàng ghi trái quyền. [Kiểm thử](../../../tests/api/test_members.py) |
| C. Phiên, giỏ, ví và tồn | **PASS** · API, SQL | Thiếu hoặc đóng phiên, món ngừng bán, số lượng sai đều bị từ chối. Vượt tồn thất bại khi tiếp nhận, không trừ dở dang. Hai lần POST tạo cùng payload trả cùng đơn. Hai lượt thanh toán đồng thời cùng đơn chỉ trừ một lần; tồn DV02 giảm 100 → 98 đúng lúc tiếp nhận. Tranh chấp hai đơn và thiếu ví sau giữ chỗ chạy qua bộ tích hợp. [Ca nghiệp vụ](../../../tests/integration/test_backend_regressions.py) |
| C. Khóa sửa đơn | **PASS** · API, Chrome và SQL trực tiếp | Mới đặt sửa được, T2 cập nhật đầu đơn. Sau nhận, Flask trả INVALID_STATE, SQL trực tiếp trên dòng đã khóa bị trigger chặn. Các test đọc đầu/dòng trước và sau. [Tích hợp T2](../../../tests/integration/test_order_lines_p3.py) · [SQL](../../../tests/sql/test_p12_database.py) |
| D. Màn hình A/B/C | **PASS** · Chrome và MySQL | Quản lý CRUD khu vực, thu ngân/quản lý chỉnh T2, quản lý xem doanh thu. So ngày 20–22/10 với SQL. Đăng xuất và đổi admin, cashier1, barista, player1 trong cùng trình duyệt. [Hồi quy P3](../../../tests/e2e/test_browser_p3.py) |
| E. Offline | **PASS** · Hai MySQL, Chrome, SQL dưới runtime/lab | Xuất từ cổng 14329, restore cổng 14330. So SHA-256 dữ liệu theo PK và danh mục constraint, index, trigger, routine. Web mở mã đã lưu, vẫn 2 dòng, 39.000 và Mới đặt. Tạo đơn local và sửa, T2 lên 30.000. Gọi 1 procedure và 1 function bằng lab. Hash nguồn giữ nguyên sau thao tác local. Sau khi tắt hẳn MySQL nguồn, Chrome vẫn đăng nhập và đọc lại đơn. [Kết quả](offline.json) · [Chrome sau khi tắt MySQL nguồn](offline_order.png) |
| E. Vận hành | **PASS** · MySQL thử | Migration 02 chạy lặp, đúng một procedure. Restore đè schema hiện có bị chặn, không tạo cấu hình. Tài khoản backup giới hạn xuất được dump. Script đổi mật khẩu seed cập nhật 10 tài khoản và mật khẩu cũ bị từ chối. [Log](ops.txt) |
| E. Oracle HTTPS, SSH và LAN nhiều thiết bị | Cloud/VPN/LAN thực | **CHƯA CHẠY.** Cần tenancy/home region, VM miễn phí còn công suất, SSH và DNS của nhóm để deploy và xác minh URL. Chưa có ca nhiều laptop trên LAN. |

Chạy từ gốc repo với Python trong venv và cấu hình TD_TEST_DB cho MySQL test:

```bash
TD_TEST_DB_PORT=14329 apps/backend/.venv/bin/python -m pytest tests/api tests/e2e -q
TD_TEST_DB_PORT=14329 apps/backend/.venv/bin/python -m pytest tests/integration tests/sql tests/test_report_evidence_paths.py -q
python3 scripts/build_sql_bundles.py --check
```

Phép thử offline dùng đúng hai lệnh export/restore với socket riêng như [hướng dẫn cloud/offline](../../../docs/demo/Oracle_Cloud_va_offline.md), rồi chạy Flask bằng runtime ở schema đích. Các tệp output của MySQL và cấu hình riêng được giữ trong thư mục tạm. Minh chứng trong repo chỉ chứa mã demo và số liệu. Các cảnh báo Connector/Python về stored_results là deprecation.

**118 ca khác nhau PASS, 0 FAIL, 0 ERROR, 0 SKIP**. Hợp các testcase trong JUnit khớp danh sách pytest thu thập. Các ca hội viên lặp giữa API và lượt Chrome/API chỉ tính một lần. Xem [tổng hợp](summary.json) và các tệp XML bên cạnh.

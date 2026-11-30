# Nghiệm thu giao diện và minh chứng ngày 29/11/2026

Phân công lấy từ JSON hiện hành, mỗi người 20%. Các trang dưới là số in ở chân trang PDF.

| Thành viên | Phần | Tài khoản đã dùng | Điểm bắt đầu | PDF |
|---|---|---|---|---|
| Nguyễn Minh Đạt (2410694) | A, lược đồ, CHECK, Q01, CRUD | admin / runtime, lab | 01_metadata.sql, 04_khu_vuc.sql; Quản lý khu vực | Hình 3.3, tr. 59 |
| Nguyễn Thành Đạt (2410709) | B, T2, tổng đơn, Thêm 1–3 | cashier1, barista / lab | 06_trigger_t2.sql, 06b_trigger_t2_sai.sql, 08_ham.sql; Chi tiết đơn dịch vụ | Hình 3.5, tr. 61 |
| Nguyễn Phúc Bảo Đạt (2410696) | C, Q02–Q03, chỉ mục vận hành | admin / runtime | 07_bao_cao.sql; Doanh thu theo ngày | Hình 3.7, tr. 62 |
| Nguyễn Hữu Tây (2413095) | FK, Q05, T1, hàm chi ví | runtime, lab | 05_trigger_t1.sql, 05b_trigger_t1_sai.sql, 08_ham.sql | Hình 2.8, tr. 39 |
| Trần Tiến Thành (2413181) | Chỉ mục thực đơn, Q04, tồn kho | runtime | 02_chi_muc.sql, 07_bao_cao.sql | Hình 2.18, tr. 49 |

A đã thêm/chọn dòng/sửa/xóa KV99. B đã tự mở đơn mới và đối chiếu tổng 15000 → 39000 → 27000 → 15000 với SQL, sau tiếp nhận khóa sửa. C đã so đủ năm trường kỳ 20–22/10, và một ngày 22/10 có bốn cột tiền bằng 0. Kết quả bốn vai trò tại [verification.json](../../evidence/app/p3_20261129/verification.json). Thu ngân gọi trực tiếp API khu vực, doanh thu ngày và ghi sổ kho nhận 403 FORBIDDEN. Pha chế sửa dòng nhận 403. Hội viên xem đơn người khác nhận 403. API sửa đơn đã tiếp nhận trả 409 INVALID_STATE.

MySQL luyện tập 8.0.46, cổng 14329. [Ca biên SQL](../../evidence/final_verification/sql_20261129.json) ghi 23 bảng, 36 CHECK, 01–31/10 trả 31 ngày, 01/10–01/11 lỗi 60001, không còn DH_SQL_T2 sau rollback. [Ảnh SQLTools và phạm vi quyền tạm](../../evidence/dbms/sqltools_20261129/README.md). Các ảnh CALL hiển thị một ô JSON, bảng web giúp đọc đủ từng ngày.

Các lượt test lịch sử 20–28/11 được giữ nguyên. Lượt mới dùng schema/user tạm riêng từng test. Xem JUnit và log trong evidence/final_verification. Cảnh báo Connector/Python stored_results là deprecation.

Chỉ có bằng chứng chạy trên máy Ubuntu hiện tại. Năm máy thành viên cần thực hiện checklist trong [runbook](runbook.md#checklist-từng-máy-trước-buổi-học). Lịch trên bìa giữ theo nguồn hiện hành của nhóm, cần kiểm tra lại chuỗi “thứ 3/8/2026, tiết 2-6” với lịch lớp trước khi in.

Kết quả mới có đủ 113 ca khác nhau đạt. API 30, tích hợp 60, Chrome/SQL từ ZIP 22, bảo toàn nguồn báo cáo 1. Cả bốn lượt có 0 FAIL, 0 ERROR, 0 SKIP. [Tổng hợp có JUnit từng nhóm](../../evidence/final_verification/summary_20261129.json).

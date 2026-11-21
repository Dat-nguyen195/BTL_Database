# MySQL trực tiếp trong VS Code ngày 21/11/2026

VS Code 1.147.0, SQLTools 0.28.6, driver MySQL 0.6.7. Hai MySQL 8.4.13 chạy riêng trên loopback. Cổng 13338 chứa schema luyện tập và schema nâng cấp. Cổng 13339 chứa schema mới từ gói ứng viên. Ứng dụng của gói ứng viên chạy ở cổng 15023 qua F5.

- `demo_cli.txt` có kết quả mysql CLI từ bộ demo, năm truy vấn và các lỗi được kiểm tra từng câu. Với mỗi ca cố ý lỗi, SELECT trước/sau giữ giá trị. Tài khoản runtime bị từ chối UPDATE trực tiếp với 1142.
- `migration_cli.txt` so sánh toàn bộ hàng và cột gốc của 23 bảng sau từng lượt nâng cấp. Bộ cài cũ lấy từ `HEAD:scripts/run.sql`, dùng schema riêng.
- `sqltools_errors.txt` ghi lỗi trực tiếp từ các câu chọn riêng trong SQLTools. `terminal_t1_t2.png` ghi hai batch đúng chạy qua mysql CLI trong terminal tích hợp của VS Code.
- Các ảnh đánh số ghi cửa sổ SQLTools khi chạy từng nhóm. Với lựa chọn nhiều câu, ảnh có thể hiển thị một trong các tab. Dùng SQL nguồn và log để đọc toàn bộ kết quả.
- `sqltools_probe.sql` là các khối đã thử. `03_delimiter.png` ghi lỗi cú pháp khi gửi DELIMITER. `04_error_batch.png` ghi lỗi câu giữa, phép đọc sau đó thấy biến phiên bằng 1. `06_tx_read.png` ghi lần đọc kế tiếp trên cùng phiên lab (ID 923) thấy tên vừa sửa trong giao dịch. Phiên mysql độc lập vẫn thấy Máy 01. ROLLBACK trả tên về Máy 01.
- `zip_web.sql` là các lệnh đối chiếu chạy trong SQLTools. `zip_web.json` ghi giá trị từ SQLTools từng bước A/B, cùng hai bộ dữ liệu C với tất cả năm trường trên ba ngày. Các ảnh `zip_*.png` là cửa sổ SQLTools trong phiên web từ bản giải nén.

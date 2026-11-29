# MySQL CLI ngày 28/11/2026 · BTL2 L09 Nhóm 09

MySQL 8.0.46 trên loopback cổng 13317. Schema minh họa riêng được tạo từ bộ cài và seed trong cây nguồn. Mỗi tệp SQL có đầu ra mysql CLI cùng tên dạng TXT và [ảnh cửa sổ terminal](../../../docs/report/latex/assets/cli_20261128/). Ảnh hiển thị đầy đủ kết quả; đối với kết quả JSON, mỗi đối tượng được xuống dòng trong cửa sổ. Hai ảnh EXPLAIN cho truy vấn thực đơn sử dụng bảng tổng hợp 20.000 dòng do bộ đo tạo. Bảng lịch sử 8.4.13 và các log cũ vẫn lưu riêng.

Q05 có thời điểm giao dịch trong `q05_data.sql`. Ba dòng đầu vào của hàm tổng đơn nằm ở `dong_don_mau.sql`. Lỗi 60009, 60002, 60015, 60011, 60001, 3819 và 1452 là các ca từ chối có chủ đích; xem mã lỗi trong tệp TXT tương ứng.

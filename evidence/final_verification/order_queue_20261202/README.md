# Kiểm thử hàng chờ tiếp nhận ngày 02/12/2026

Chrome 158.0.8127.88, MySQL 8.0.46-0ubuntu0.24.04.5 trên cổng thử riêng 14331. Lượt cuối có **21 PASS, 0 FAIL, 0 ERROR, 0 SKIP** qua Chrome, API và SQL. [JUnit](final.xml) · [Số liệu](results.json)

| Ca | Kết quả |
|---|---|
| Cashier1 mở sẵn chi tiết | Hàng chờ ban đầu hiển thị được đơn đã tạo trước đăng nhập. API lọc MoiDat rồi mới phân trang. Với pageSize 1, đơn cũ QUEUE_A ở trang 1 và đơn mới ở trang 2. |
| Player1 đặt DV01 × 2 tại M02 | Đơn `OB1B94743ACD4A126004` tự xuất hiện sau **0,377 giây** kể từ phản hồi POST 201 được quan sát ở cửa sổ player1. Tổng 30.000 đồng. Cashier1 vẫn xem QUEUE_A và giữ số lượng 7 chưa lưu. |
| Bấm nút trên dòng mới | MySQL chuyển đúng mã `OB1B94743ACD4A126004` từ MoiDat sang DaTiepNhan, tổng giữ 30.000 đồng. Tồn DV01 giảm **50 → 48**. Mã trong chi tiết và Xử lý đơn khớp. Player1 bấm Làm mới đơn và thấy Đã tiếp nhận. |
| Hai thu ngân nhận đồng thời | Hai yêu cầu trên QUEUE_RACE đều trả 200. Một giao dịch thực hiện và một phản hồi replay. DV01 giảm 48 → 46. |
| Thiếu tồn và lỗi kết nối | QUEUE_SHORT trả 409 INSUFFICIENT_STOCK, vẫn MoiDat, tồn giữ 46. Khi chặn mạng, lỗi tải khác với trạng thái trống. Poll dừng khi rời màn hình hoặc đăng xuất. |
| Phân quyền và tra mã | Quản lý đọc được hàng chờ. Hội viên nhận 403 khi gọi trực tiếp và chỉ thấy đơn thuộc mình. Khi sửa ô tra mã, phần Xử lý đơn bỏ mã cũ. Đơn hợp lệ có mã pending vẫn đọc qua API chi tiết. |

[Ảnh player1](player1-moi-dat.png) và [ảnh cashier1](cashier1-don-cho.png) chụp cùng mã `OB1B94743ACD4A126004` trước khi tiếp nhận. Ảnh thu ngân cho thấy đơn mới trong hàng chờ trong khi đang xem QUEUE_A.

```bash
TD_TEST_DB_PORT=14331 TD_QUEUE_EVIDENCE_DIR=evidence/final_verification/order_queue_20261202 \
  apps/backend/.venv/bin/python -m pytest -q tests/e2e tests/api/test_read_validation.py \
  tests/integration/test_order_lines_p3.py
```

Câu SELECT đối chiếu trạng thái, tổng tiền và tồn chạy trực tiếp trong [test trình duyệt](../../../tests/e2e/test_pending_queue.py). Các ca hồi quy có cảnh báo deprecation từ mysql.connector cho stored_results.

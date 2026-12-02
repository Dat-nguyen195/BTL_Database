# Demo hàng chờ tiếp nhận đơn

Mở hai phiên trình duyệt độc lập cùng URL Flask và cùng MySQL. Đăng nhập `player1` ở cửa sổ thứ nhất và `cashier1` ở cửa sổ thứ hai. Dùng quy trình mở phiên hiện hành để `player1` có phiên hợp lệ, rồi để thu ngân mở **Chi tiết đơn dịch vụ**.

| Thao tác của player1 | Điều cashier1 nhìn thấy |
|---|---|
| Mở **Phiên và ví của tôi** và bấm **Làm mới** nếu phiên vừa mở. | **Đơn chờ tiếp nhận** nằm đầu màn hình. Đơn đã đặt trước khi đăng nhập cũng hiện, theo thứ tự đặt. Nếu hàng chờ trống, web hiển thị **Chưa có đơn chờ tiếp nhận**. |
| Bấm **Đặt món tại máy**, chọn DV01 × 2 và **Tạo đơn**. **Đơn của tôi** hiển thị mã mới, **Mới đặt**, 30.000 đồng. | Trong vòng 5 giây ở môi trường demo local, hàng chờ tự hiện đúng mã, giờ đặt, kênh **Tại máy**, máy và 30.000 đồng. Đơn đang mở và lượng đang nhập vẫn giữ nguyên. |
| Giữ màn hình **Đơn của tôi**. | Bấm mã hoặc vùng dữ liệu trên dòng để xem món. Bấm **Tiếp nhận** ngay trên dòng để nhận đúng đơn đó. Dòng biến mất khỏi hàng chờ và phần chi tiết cùng phần **Xử lý đơn** chuyển sang mã vừa nhận. |
| Bấm **Làm mới đơn** trên đơn đang mở để xem **Đã tiếp nhận**. | Cùng mã hiển thị **Đã tiếp nhận**, tổng vẫn là 30.000 đồng. Thu ngân có thể tiếp tục xử lý hoặc chọn đơn khác. |

Trong SQLTools, mở [09b_web_chi_tiet_don.sql](../../database/demo/09b_web_chi_tiet_don.sql). Dán đúng mã từ trình duyệt vào `WHERE`, chạy trước và sau khi nhận. Đầu đơn chuyển `MoiDat` → `DaTiepNhan`, DV01 × 2 và tổng 30.000 đồng giữ nguyên. Chạy thêm câu dưới trước và sau để kiểm tra tồn DV01 giảm đúng 2.

```sql
SELECT MaDichVu, SoLuongTon FROM DICH_VU WHERE MaDichVu = 'DV01';
```

Ô tra mã vẫn dùng để tìm đơn cũ. Nếu hai thu ngân cùng nhận, cả hai có thể đọc kết quả của cùng một đơn. Chỉ giao dịch đầu tiên trừ tồn. Nếu thiếu tồn, hàng chờ giữ đơn và hiển thị lý do. Khi mất kết nối web, thông báo **Không tải được danh sách đơn chờ** xuất hiện cùng dữ liệu đã tải lần gần nhất nếu có. Hàng chờ tự cập nhật lại khi kết nối trở lại.

[Minh chứng trên hai phiên Chrome cùng MySQL](../../evidence/final_verification/order_queue_20261202/README.md)

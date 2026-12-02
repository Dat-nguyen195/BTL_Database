# Nghiệm thu laptop làm máy chủ demo ngày 02/12/2026

Lượt kiểm thử dùng bản sao dự án trong đường dẫn có khoảng trắng, container MySQL 8.4.13 riêng trên cổng loopback 14333, schema `quan_net_btl2_vscode` và Flask cổng 15333. Cấu hình của nhóm dùng container `btl2-vscode-mysql`, MySQL 13317 và Flask 5000. Các giao dịch kiểm thử được ghi vào MySQL thử nghiệm.

| Hạng mục | Kết quả quan sát | Minh chứng |
| --- | --- | --- |
| Web local và SQLTools dùng cùng MySQL | Đạt. Cashier1 mở phiên M02, player1 đặt DV01 × 2. Đơn tự lên hàng chờ. Sau khi nhận, cùng mã `O50B796E63EA26BF4521` chuyển từ `MoiDat` sang `DaTiepNhan`, tổng 30.000 đồng, tồn DV01 từ 50 xuống 48. | [Player1](player1.png), [Cashier1](cashier1.png), [SQLTools](sqltools.png), [SELECT](order-select.sql), [kết quả](order.json) |
| HTTPS và xác minh email | Đạt. Quick Tunnel thử với cloudflared 2026.11.2 chuyển hướng 302 tới `/authorize` và hiện màn hình xác minh email. | [Log vòng đời](lifecycle.txt) |
| Đăng nhập và đối chiếu từ 4G/5G hoặc Wi-Fi khác | Chưa xác minh. Cần một lượt trên thiết bị dùng mạng khác, thành viên tự nhập PIN rồi chụp đúng mã đơn và trạng thái sau đăng nhập. | [Hướng dẫn thao tác](../../../docs/demo/Laptop_server_demo.md) |
| Bật khi dịch vụ dừng, bật lại khi đang chạy, tắt hai lần và mở lại | Đạt trên bản sao. Bật liên tiếp giữ URL. Tắt tunnel vẫn mở được web và truy vấn MySQL. Bật sau khi tắt cấp URL mới. | [Log vòng đời](lifecycle.txt) |
| Hai task của VS Code và lời nhắc email | Bật và tắt từ menu Tasks với tệp email riêng trên thư mục có khoảng trắng. VS Code hiện lời nhắc nhập ẩn. Nhập hai địa chỉ trên terminal Linux đã qua kiểm tra ẩn ký tự. Lượt gõ tự động qua giao diện VS Code chưa tạo được tunnel. | [Log hệ thống](ops.txt) |
| Connector chết, cổng web bị chiếm, trạng thái từ lần khởi động trước | Một lần mở lại sau khi connector chết báo lỗi Cloudflare. Thử lại thành công và cấp URL mới. Cổng bị chiếm được báo đúng, listener được giữ nguyên. Định danh lần khởi động trước được mô phỏng. Chưa đo khi laptop thực sự khởi động lại hoặc mất mạng. | [Log vòng đời](lifecycle.txt), [log hệ thống](ops.txt) |
| Hồi quy | 8 đạt, 0 lỗi, 0 bỏ qua. Các nhóm gồm bảo vệ nhận dạng Flask, vòng đời tunnel, hàng chờ tiếp nhận, dữ liệu dùng chung, trình duyệt Phần 3 và đường dẫn minh chứng báo cáo. | [JUnit XML](regression.xml) |

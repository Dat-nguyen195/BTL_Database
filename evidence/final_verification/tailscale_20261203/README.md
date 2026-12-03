# Kiểm thử máy chủ demo qua Tailscale · 03/12/2026

| Hạng mục | Kết quả thực tế | Phạm vi |
|---|---|---|
| Flask và MySQL trên laptop chủ | Container đang dừng được khởi động. Web trả HTTP 200. Phép thử nhận dạng có chữ ký xác nhận đúng Flask và đúng database. SELECT trả `quan_net_btl2_vscode`, MySQL 8.4.13. Docker chỉ xuất `3306/tcp` ở `127.0.0.1:13317`. | Dùng tài khoản ứng dụng, chỉ đọc dữ liệu nhóm. Lần bật tiếp theo dùng lại Flask đang chạy. |
| Đăng nhập sau khi đợi 5 phút, đặt đơn, tiếp nhận | Chrome 158, MySQL thử 8.4.13. Trang đăng nhập mở 300,005 giây trước khi player1 đăng nhập. Đơn `OD2EEC252C1BF6681657` tự xuất hiện sau 1,890 giây. Tổng 30.000 đồng, SQL đọc đúng `MoiDat` rồi `DaTiepNhan`, tồn DV01 từ 50 xuống 48. | Hai phiên Chrome local dùng chung Flask và cùng schema thử. [Kết quả SQL và thời gian](results.json) · [ảnh player1](player1-moi-dat.png) · [ảnh cashier1](cashier1-don-cho.png) |
| Hồi quy ứng dụng | **10 PASS, 0 FAIL, 0 SKIP**, 352,83 giây, 75 cảnh báo deprecated trong bộ kiểm thử. Bao gồm tranh chấp tiếp nhận, thiếu tồn và quyền đọc hàng chờ. | Schema thử do fixture tạo trên container riêng, cổng 14333. Container trở về trạng thái dừng sau lượt chạy. [JUnit](regression.xml) |
| Kiểm tra trình chạy Serve | **3 PASS, 0 FAIL, 0 SKIP**. Bao phủ bật hai lần, tắt hai lần, bật lại, cấu hình 443 có chủ khác, Funnel, trạng thái chưa đăng nhập, nhận diện mạng dùng chung và mạng khác cấu hình. | Mô phỏng trạng thái CLI, dùng tiến trình con và tín hiệu dừng thật. [JUnit](serve-lifecycle.xml) |
| Tailscale thật trên laptop | CLI/daemon userspace 1.106.3. Máy chuyển từ `NeedsLogin` sang `Running`. Lệnh Serve thực trả `Serve is not enabled on your tailnet. Contact your administrator.` Mạng đang thấy 328 peer và 245 danh tính tính cả máy chủ, MagicDNS tắt, số tên miền chứng chỉ bằng 0. Task sau cập nhật dừng trước khi mở Serve trên mạng đó. | Chờ tailnet đúng phạm vi năm người và cho phép HTTPS. Hai lần tắt khi chưa có Serve đều thành công, HTTP local sau đó vẫn là 200. |
| Sau khi chuyển sang mạng Personal | Laptop ở trạng thái `Running`, MagicDNS bật và không có thiết bị ngang hàng đang hiển thị. CLI Serve in trang duyệt HTTPS, rồi hết thời gian chờ. Số tên miền chứng chỉ còn 0 và chưa có cấu hình Serve. | Cần chủ mạng cấp quyền HTTPS. |
| HTTPS thật trên mạng Personal | Chủ mạng đã cấp quyền HTTPS. Bật hai lần trả cùng URL. Tắt lần đầu gỡ cấu hình Serve, tắt lần hai trả trạng thái không có link. Flask vẫn HTTP 200, phép thử có chữ ký vẫn xác nhận MySQL `quan_net_btl2_vscode`. Bật lại dùng cùng URL. Curl qua `tailscale nc` xác minh TLS thành công, HTTP 200 và nội dung đúng trang BTL2. | Từ laptop chủ, qua Serve thật. Đích proxy duy nhất là `http://127.0.0.1:5000` trên HTTPS 443, cấu hình không có Funnel. |
| Đăng nhập qua Serve thật sau 5 phút | Chrome tải trang qua HTTPS. Cashier1 đăng nhập và đọc hàng chờ HTTP 200. Player1 đợi 300,022 giây, đăng nhập HTTP 200 và nhận HTTP 403 khi yêu cầu hàng chờ thu ngân. | Hai phiên Chrome trên laptop chủ, dùng dữ liệu nhóm ở chế độ chỉ đọc. [Kết quả Chrome qua HTTPS](serve-browser.json) |
| HTTPS từ thiết bị thành viên | **Chưa xác minh**. Cần mở URL qua 4G/5G, đợi 5 phút, đăng nhập, đối chiếu cùng mã đơn trên laptop và thử khi thiết bị ngắt Tailscale. | Chưa có ảnh từ thiết bị ở mạng khác. [Các bước trên thiết bị](../../../docs/demo/Tailscale.md) |
| PDF hiện hành | SHA-256 cả hai bản `main.pdf` và `BTL2_L09_Nhom09_P1_P2_P3.pdf` là `6d5d387bd1e445dd8e574a7398cb8f9f9a3212f1cd1fa99ae5cb0877dc6dd110`. | So trực tiếp hai tệp sau thay đổi. |

Để lặp lại lượt Chrome có chờ 5 phút, cấu hình MySQL **thử riêng** theo [hướng dẫn test](../../../tests/README.md), đặt `TD_QUEUE_IDLE_LOGIN=1` và `TD_QUEUE_EVIDENCE_DIR` tới thư mục minh chứng mới. Từ gốc dự án chạy

```bash
apps/backend/.venv/bin/python -m pytest -q tests/e2e/test_pending_queue.py tests/e2e/test_tunnel_session.py tests/api/test_demo_host.py tests/e2e/test_shared_demo.py tests/e2e/test_browser_p3.py tests/test_report_evidence_paths.py
apps/backend/.venv/bin/python -m pytest -q tests/api/test_tailscale_demo.py
```

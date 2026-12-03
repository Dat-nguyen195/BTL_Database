# Chạy laptop làm máy chủ demo cho nhóm

Để dùng phương án Tailscale của nhóm, mở [Bật máy chủ demo qua Tailscale](Tailscale.md). Các bước dưới đây dành cho Cloudflare Quick Tunnel.

Laptop của Nguyễn Thành Đạt chạy một Flask và một MySQL. Các thành viên dùng link HTTPS gửi yêu cầu tới Flask. SQLTools trên laptop chủ đọc cùng MySQL qua loopback. Mỗi người dùng một phiên trình duyệt riêng khi đăng nhập các vai trò khác nhau.

## Chuẩn bị một lần trên laptop chủ

1. Trong VS Code mở thư mục `BTL2_Database_HK261` hoặc thư mục cha `Assignment` chứa dự án. Chuẩn bị Python venv, Flask và bộ MySQL hiện hành theo [hướng dẫn MySQL và SQLTools](Huong_dan_demo_MySQL_SQLTools.md). Container `btl2-vscode-mysql` cần có sẵn. Tài khoản ứng dụng trong `.env` cần đăng nhập được vào `127.0.0.1:13317/quan_net_btl2_vscode`. Flask mặc định ở `127.0.0.1:5000`. Lệnh bật dùng database đã cài. Khi container đang dừng, lệnh khởi động nó với dữ liệu đã có.
2. Cài [cloudflared chính thức](https://github.com/cloudflare/cloudflared/releases/latest) và kiểm tra `cloudflared tunnel --help` có `--allowed-mail`. Trình chạy hỗ trợ binary trong PATH và `~/.local/bin`. Laptop thử dùng cloudflared 2026.11.2 và Linux. Mỗi khách được phép vẫn cần đăng nhập BTL2 sau khi xác minh email.
3. Mỗi lần bật mới, nhập một hoặc nhiều địa chỉ email cụ thể ở lời nhắc nhập ẩn trong Terminal VS Code. Có thể lưu danh sách vào tệp riêng `.demo-host-emails` ở gốc dự án, mỗi dòng một địa chỉ hoặc phân cách bằng dấu phẩy. Git và công cụ đóng gói bỏ qua tệp này. Khi đổi danh sách, tắt link hiện tại rồi bật link mới. Chỉ mời thành viên đã đồng ý dùng email cho buổi demo.

## Mỗi buổi demo

1. Mở Command Palette bằng **Ctrl+Shift+P**, chọn **Tasks: Run Task**, rồi **BTL2: Bật máy chủ demo cho nhóm**. Nhập email nếu Terminal hỏi. Sao chép dòng **Link HTTPS cho nhóm**. Lần bật thứ hai trả lại **Link HTTPS đang hoạt động** nếu tunnel cũ còn kết nối. Giữ laptop bật, có Internet và tắt chế độ tự ngủ trong buổi demo.
2. Thành viên mở link bằng trình duyệt. Để kiểm chứng từ mạng khác, trên điện thoại tắt Wi‑Fi và bật 4G/5G, mở link rồi dùng email đã mời. Thành viên tự nhập mã PIN Cloudflare gửi. Sau cổng xác minh, đăng nhập tài khoản demo được chỉ định. Ảnh nghiệm thu nên chụp trang ứng dụng đã vào được, cùng mã đơn và trạng thái. Nếu cần chứng minh bước xác minh, chụp màn hình trước khi điền email. Che địa chỉ email, PIN và các thông tin cá nhân.
3. Để đối chiếu theo bảng dưới, người giữ laptop mở SQLTools chọn kết nối cùng schema với Flask, mở [09b_web_chi_tiet_don.sql](../../database/demo/09b_web_chi_tiet_don.sql) và điền mã đơn vừa tạo vào `WHERE`. Chạy **Run Selected Query**.

| Player1 | Cashier1 | SQLTools trên laptop chủ |
|---|---|---|
| Chờ phiên hợp lệ, vào **Phiên và ví của tôi** rồi bấm **Làm mới**. | Chọn một máy khả dụng, tìm đúng player1 và mở phiên theo quy trình hiện hành. Mở **Chi tiết đơn dịch vụ**. | Kiểm tra schema qua `SELECT DATABASE();`. |
| Chọn **Đặt món tại máy**, đặt DV01 × 2. Ghi mã thực tế trong **Đơn của tôi**. | Hàng chờ tự hiện mã mới và 30.000 đồng. Có thể tra lại mã trong ô **Đọc đơn**. | Cùng mã ở `MoiDat`, DV01 × 2, đơn giá 15.000 đồng và tổng 30.000 đồng. |
| Sau khi thu ngân nhận, bấm **Làm mới đơn**. | Bấm **Tiếp nhận** trên đúng dòng. Chi tiết chuyển sang mã vừa nhận và trạng thái **Đã tiếp nhận**. | Chạy lại SELECT. Mã, số lượng và tổng giữ nguyên, trạng thái là `DaTiepNhan`. |

Kết thúc buổi, chọn **Tasks: Run Task → BTL2: Tắt link demo**. Web local và MySQL vẫn dùng được. Nếu laptop khởi động lại hoặc cloudflared đã thoát, bật lại để lấy link mới. Nếu Internet chỉ mất tạm thời, kiểm tra kết nối rồi chạy lại lệnh bật để kiểm tra link hiện có. Muốn đổi sang URL mới, tắt link cũ rồi bật lại.

Có thể chạy hai lệnh tương đương từ Terminal tại gốc repo. Đặt đường dẫn trong dấu ngoặc kép nếu gọi bằng đường dẫn tuyệt đối có khoảng trắng.

```bash
apps/backend/.venv/bin/python scripts/demo_host.py start
apps/backend/.venv/bin/python scripts/demo_host.py stop
```

| Lỗi trong Terminal | Kiểm tra |
|---|---|
| Docker hoặc MySQL | Docker Engine đang chạy, tên container đúng, cổng 13317 chỉ bind loopback, tài khoản app và schema trùng cấu hình SQLTools. |
| Flask hoặc cổng 5000 | Nếu Flask đang chạy từ bản cũ chưa có kiểm tra nhận dạng, dừng phiên Flask cũ trong VS Code một lần rồi dùng task mới. Nếu cổng do ứng dụng khác giữ, giải phóng cổng hoặc cập nhật BACKEND_PORT trong `.env`. Khi Flask đang chạy đúng schema và đã có kiểm tra nhận dạng, task dùng lại tiến trình đó. |
| Tunnel hoặc email | Kiểm tra Internet, phiên bản cloudflared, địa chỉ được mời và trạng thái `/ready` mà task kiểm tra. Link Quick Tunnel mới có thể mất một lúc để DNS truy cập được. Link thử bị tắt hết sau khi nghiệm thu local. |
| Cloudflare báo lỗi ở `/.cloudflared/qt-auth/callback` | Với `Bad Request`, mở lại link gốc trong trình duyệt cho phép cookie và nhập mã mới trong cùng tab. Với `Forbidden` do email không khớp, đối chiếu dòng **Đến/To** trong thư xác minh với một dòng trong `.demo-host-emails`. Dùng đúng cả dấu chấm và tên miền hiển thị. Sau khi sửa danh sách, tắt link rồi bật để áp dụng. |
| Đã qua PIN nhưng web báo phiên Cloudflare không còn hợp lệ | Mở lại link gốc để xác minh. Nếu lỗi lặp lại ngay sau PIN, Quick Tunnel có thể cắt phiên quá sớm. Đối chiếu mã `401` tại tunnel và kiểm tra Flask có nhận `POST /api/v1/auth/login` hay chưa. Xem [lỗi phiên xác minh Quick Tunnel](https://github.com/cloudflare/cloudflared/issues/1752). |

Xem [kết quả đã đo](../../evidence/final_verification/laptop_host_20261202/README.md). Trang xác minh email đã được kiểm tra qua HTTPS bằng tunnel thử. Đăng nhập và đối chiếu từ điện thoại 4G/5G còn cần lượt kiểm tra của nhóm.

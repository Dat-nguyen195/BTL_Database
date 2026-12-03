# Dùng laptop của Nguyễn Thành Đạt làm máy chủ qua Tailscale

Năm thành viên vào cùng web qua HTTPS trong mạng riêng của nhóm (tailnet). Mỗi người cần Tailscale trên thiết bị của mình và tài khoản ứng dụng BTL2 phù hợp với vai trò. Flask và SQLTools trên laptop chủ cùng dùng MySQL `quan_net_btl2_vscode`. Gói Personal hiện hành miễn phí cho tối đa sáu người. [Bảng giá Tailscale](https://tailscale.com/pricing)

## Làm một lần

1. **Chủ máy** đăng nhập Tailscale bằng tài khoản cá nhân và chọn tailnet riêng của nhóm. Trên laptop của Đạt, daemon chạy theo tài khoản Linux. Nếu chưa đăng nhập, chạy hai lệnh dưới tại Terminal và mở đường dẫn mà lệnh thứ hai in ra. Nếu trang yêu cầu duyệt máy, kiểm tra tên `btl2-l09-nhom09` trong mục Machines. Liên kết xác nhận máy dành cho chủ máy.
2. **Chủ mạng** mở [Users](https://login.tailscale.com/admin/users), mời bốn thành viên bằng tài khoản riêng với vai trò Member. Kiểm tra người dùng và thiết bị trong mạng. Với tailnet đang có người ngoài nhóm, chủ mạng cần giới hạn quyền đến TCP 443 của máy demo cho đúng nhóm trước khi bật Serve. [Quản lý người dùng](https://tailscale.com/docs/features/sharing/how-to/invite-any-user)
3. **Mỗi thành viên** cài [ứng dụng Tailscale](https://tailscale.com/download) trên máy hoặc điện thoại, nhận lời mời, đăng nhập bằng đúng tài khoản và chuyển sang tailnet của nhóm. Trên máy chủ, bật MagicDNS và HTTPS trong [DNS](https://login.tailscale.com/admin/dns) nếu được yêu cầu. Giao diện nằm sau Tailscale Serve, chỉ thành viên có quyền mới mở được. [Hướng dẫn Serve](https://tailscale.com/docs/reference/tailscale-cli/serve)
4. **Chuẩn bị dữ liệu trên laptop chủ** theo [hướng dẫn SQLTools](Huong_dan_demo_MySQL_SQLTools.md). Task cần container `btl2-vscode-mysql`, cổng MySQL `127.0.0.1:13317`, Flask `127.0.0.1:5000` và tài khoản runtime hiện hành trong cấu hình local. Task dùng lại dữ liệu mỗi lần bật.

```bash
systemctl --user start btl2-tailscaled.service
"$HOME/.local/share/btl2-tailscale/bin/tailscale" --socket="$XDG_RUNTIME_DIR/btl2-tailscale/tailscaled.sock" up --hostname=btl2-l09-nhom09 --accept-dns=false --accept-routes=false
```

Hai lệnh trên dành cho bản Tailscale userspace đã cài trên laptop của Đạt. Trên một máy chủ Linux dùng gói hệ thống, dùng CLI `tailscale` theo [hướng dẫn Linux](https://tailscale.com/docs/install/linux), đăng nhập bằng `sudo tailscale up` rồi cấp quyền cho tài khoản dùng VS Code bằng `sudo tailscale set --operator="$USER"`. Trên laptop chủ, mở web trực tiếp ở `http://127.0.0.1:5000`.

Nếu CLI báo `Success` nhưng mạng đang chọn vẫn là `hcmut.edu.vn`, dùng CLI ở trên với `login` thay cho `up` và giữ nguyên các cờ. Sao chép đường dẫn mới vào cửa sổ Chrome ẩn danh, chọn **Google → Sử dụng tài khoản khác** rồi đăng nhập bằng Gmail cá nhân. Nếu có trang chọn mạng, chọn tailnet Personal do bạn sở hữu. Chạy lại CLI với `switch --list` thay cho toàn bộ phần từ `login` trở đi để xem hồ sơ đang hoạt động, được đánh dấu `*`. Tài khoản Gmail cá nhân có thể tạo tailnet Personal miễn phí. [Hướng dẫn tạo tailnet](https://tailscale.com/docs/how-to/quickstart)

Nếu chủ ý dùng một mạng chia sẻ, nhờ quản trị viên kiểm tra quyền từ từng nhóm người dùng đến cổng TCP 443 của laptop. Khi mạng có hơn năm danh tính nhìn thấy, task yêu cầu người vận hành xác nhận mạng đã kiểm quyền bằng cách đặt `DEMO_TAILNET_SUFFIX` trong `.env` local bằng đúng hậu tố DNS của mạng đó (xem trang DNS). Biến này chỉ đối chiếu đúng mạng mỗi lần chạy. Quyền truy cập do chính sách của tailnet thực thi.

## Mỗi buổi demo

1. Đạt mở dự án hoặc thư mục cha Assignment trong VS Code, nhấn **Ctrl+Shift+P → Tasks: Run Task → BTL2: Bật demo Tailscale**. Nếu Terminal yêu cầu cho phép HTTPS, mở trang quản trị được in và duyệt. Khi xuất hiện **Link HTTPS cho nhóm**, sao chép nguyên URL gửi cho các thành viên. Khi task phục vụ đúng ứng dụng, bấm bật lần nữa sẽ in lại cùng URL. Giữ laptop thức, đăng nhập Linux và có Internet suốt buổi.
2. Thành viên bật Tailscale, mở URL và đăng nhập web bằng tài khoản BTL2. Cả hai người dùng cùng URL, mỗi người dùng một phiên trình duyệt riêng. Để nghiệm thu khác mạng, dùng điện thoại bật dữ liệu di động, tắt Wi-Fi và giữ Tailscale kết nối.
3. Kết thúc, chọn **BTL2: Tắt demo Tailscale**. Mở tab mới trên máy thành viên và thử lại URL. Trên laptop, mở lại web loopback và chạy `SELECT DATABASE(), VERSION();` trong SQLTools. Lần sau chọn tác vụ bật để phục vụ lại. Nếu laptop vừa khởi động, đăng nhập Linux trước khi bật task.
4. Nếu đang chuyển từ Quick Tunnel, sau khi đã đo thành công từ mạng khác, chủ máy có thể dùng tác vụ **BTL2: Tắt link demo** để tắt riêng link Cloudflare cũ. [Hướng dẫn Cloudflare đã dùng trước đây](Laptop_server_demo.md)

Từ Terminal ở thư mục gốc dự án, hai lệnh tương đương là

```bash
apps/backend/.venv/bin/python scripts/demo_host.py tailscale-start
apps/backend/.venv/bin/python scripts/demo_host.py tailscale-stop
```

| Thao tác của player1 | Điều cashier1 nhìn thấy và đối chiếu trên laptop |
|---|---|
| Mở trang trên thiết bị khác mạng, đợi 5 phút rồi đăng nhập. | Đăng nhập bằng phiên riêng, mở phiên chơi hợp lệ cho đúng hội viên trên máy trống theo luồng hiện có. Mở **Chi tiết đơn dịch vụ**. |
| Vào **Đặt món tại máy**, chọn DV01 × 2. Ghi mã thật trong **Đơn của tôi** và chụp màn hình. | Hàng chờ tự hiện cùng mã và 30.000 đồng trong 5 giây. Đối chiếu mã đơn, chi tiết và tồn DV01 trước khi nhận. |
| Sau khi thu ngân nhận, bấm **Làm mới đơn**. Cùng mã hiển thị **Đã tiếp nhận**. | Bấm **Tiếp nhận** trên đúng dòng. Chạy lại SQL theo mã vừa ghi. Trạng thái chuyển từ `MoiDat` sang `DaTiepNhan`, tổng 30.000 đồng, tồn DV01 giảm đúng 2. |

Dùng [SQL đối chiếu](../../database/demo/09b_web_chi_tiet_don.sql) và [kịch bản hàng chờ](Hang_cho_tiep_nhan.md). Lưu ảnh hai màn hình cùng mã, kết quả SELECT và mạng dùng để thử. Trên thiết bị từ xa, tạm ngắt Tailscale rồi mở lại URL trong tab mới để kiểm tra giới hạn truy cập. Bật lại trước khi tiếp tục. [Minh chứng kiểm thử](../../evidence/final_verification/tailscale_20261203/README.md)

Để ghi tồn kho trước và sau khi nhận, chạy trong SQLTools trên cùng kết nối

```sql
SELECT DATABASE(), MaDichVu, SoLuongTon FROM DICH_VU WHERE MaDichVu = 'DV01';
```

## Khi gặp lỗi

- **Chưa kết nối Tailscale**. Trên laptop Đạt, dùng lệnh CLI ở mục đầu, thay toàn bộ phần từ `up` trở đi bằng `status`. Nếu hiện `Logged out`, chạy lại lệnh `up` và hoàn tất xác nhận đúng máy. Trên thiết bị khách, kiểm tra tài khoản và tailnet đang chọn.
- **Cổng HTTPS đã dùng hoặc có Funnel**. Task dừng để bảo toàn cấu hình đang chạy. Kiểm tra bằng CLI trên với `serve status --json`. Chủ máy xác định dịch vụ giữ cổng trước khi thay đổi.
- **Web local mở được, thiết bị khách chưa vào được**. Kiểm tra máy chủ còn thức, Tailscale của hai máy đã kết nối, MagicDNS, HTTPS và quyền TCP 443. Sau khi kết nối mạng lại, bật task để kiểm tra cấu hình Serve.
- **Web local lỗi hoặc task dừng ở MySQL/Flask**. Kiểm tra Docker, cổng loopback, tên schema và tài khoản runtime trong cấu hình SQLTools. Task chỉ dùng lại Flask sau khi xác minh đúng bản dự án và MySQL.

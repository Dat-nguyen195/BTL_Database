# Oracle Cloud Always Free và demo offline

## Cài cloud một lần

Oracle công bố miễn phí **1.500 OCPU-giờ và 9.000 GB-giờ mỗi tháng** cho A1 trong tài khoản Free Tier, tương đương 2 OCPU và 12 GB chạy cả tháng. Chọn **VM.Standard.A1.Flex, 1 OCPU, 6 GB RAM, Ubuntu 24.04 ARM64, một boot volume 50 GB mặc định hiệu năng**, trong home region của tenancy. Một tháng 31 ngày dùng 744 OCPU-giờ và 4.464 GB-giờ với cấu hình này. Tính cả dung lượng miễn phí đã dùng ở tài khoản. Xem nhãn miễn phí, hạn mức còn lại và giá ước tính 0 trước khi tạo. Hạn mức boot/block tổng là 200 GB. Nếu hết công suất, thử availability domain khác trong cùng home region hoặc đợi. Oracle có thể thu hồi máy ít sử dụng theo điều kiện của họ. [Oracle Always Free Resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)

1. Chủ tenancy đăng nhập OCI Console, tạo VM bằng SSH public key, kiểm tra home region, công suất và nhãn Always Free. Đặt máy trong public subnet có đường ra Internet. Cho vào TCP 443 và 80 để cấp chứng chỉ Caddy. Giới hạn TCP 22 theo địa chỉ quản trị/nhóm tại NSG và firewall của máy. Kiểm tra cả security list mặc định của subnet. Giữ MySQL bind `127.0.0.1:3306`, Flask bind `127.0.0.1:5000`. Dùng tên miền có sẵn của nhóm/cơ sở, trỏ DNS A vào IP của VM và chỉ bật public HTTPS sau bước 4.
2. Cài Python 3.12, venv, MySQL server/client và Caddy trên Ubuntu. Đặt checkout đúng phiên bản vào `/opt/btl2` và tạo user hệ thống `btl2` chỉ đọc được mã. Cài dependency trong venv riêng và Gunicorn cố định phiên bản. Kiểm tra `SELECT VERSION()` và bản vá của máy trước khi mở site.

   ```bash
   sudo apt-get update
   sudo apt-get install -y python3-venv mysql-server mysql-client caddy
   sudo useradd --system --no-create-home --shell /usr/sbin/nologin btl2
   sudo python3 -m venv /opt/btl2/.venv
   sudo /opt/btl2/.venv/bin/pip install -r /opt/btl2/apps/backend/requirements.lock gunicorn==23.0.0
   ```

3. Cài schema **mới** bằng `sudo mysql < scripts/run.sql`. Với schema cloud đã dùng từ bản cũ, sao lưu và áp dụng `database/migrations/01_p3_upgrade.sql` nếu chưa có P3, rồi chạy `sudo mysql --database=quan_net_btl2_vscode < database/migrations/02_members.sql`. Runtime cài theo quyền trong `database/00_bootstrap/01_vscode_accounts.sql`. Trên cloud chỉ chạy đoạn tạo quyền app của tệp, đổi mẫu host `'%'` thành `'localhost'` và đặt tên runtime riêng nếu cần. Lab có quyền ghi phục vụ demo offline. Cho SQLTools cloud một tài khoản riêng chỉ SELECT các bảng sẽ đối chiếu.
4. Seed có tài khoản giả và mật khẩu công khai. Trước khi mở HTTPS, đổi mật khẩu web cho mọi tài khoản seed bằng lệnh dưới. Chia sẻ thông tin riêng cho nhóm, dùng CCCD và tên giả khi demo. Tạo `/etc/btl2/app.env` từ `.env.example` ở chế độ 0600, với `DB_HOST=127.0.0.1`, `DB_PORT=3306`, đúng schema, runtime riêng, `APP_MODE=Cloud`, `SESSION_COOKIE_SECURE=true`. Tạo `SECRET_KEY` ngẫu nhiên cho cloud, thí dụ `openssl rand -hex 32`. systemd đọc tệp môi trường trước khi hạ quyền sang user btl2.

   ```bash
   sudo /opt/btl2/.venv/bin/python /opt/btl2/scripts/rotate_cloud_demo_passwords.py --output /root/btl2-web-accounts.json
   sudo install -m 0644 infrastructure/oci/btl2-{web,worker}.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now mysql btl2-web btl2-worker
   ```

5. Đặt cấu hình Caddy từ `infrastructure/oci/Caddyfile` vào `/etc/caddy/Caddyfile`, thay chỗ giữ tên miền bằng DNS của nhóm. Validate qua `sudo caddy validate --config /etc/caddy/Caddyfile`, rồi `sudo systemctl enable --now caddy` và `sudo systemctl reload caddy`. Kiểm tra qua mạng ngoài bằng `curl -fsS https://TEN-MIEN/api/v1/environment`. Đăng nhập hai phiên riêng, tạo đơn ở phiên thứ nhất, đọc ở phiên thứ hai, so mã và tổng trong SQLTools. Sau khi reboot VM, kiểm tra cả web và worker qua `systemctl is-active btl2-web btl2-worker`.
6. Để xuất từ laptop, quản trị tạo một user backup localhost riêng với SELECT/SHOW VIEW/TRIGGER trên schema và SHOW_ROUTINE để mysqldump đọc definition. Tài khoản này đọc toàn bộ bản sao, bao gồm hash web. Cấp cho người chịu trách nhiệm bảo quản snapshot. Kiểm tra dump và metadata trước buổi demo. Dừng các đợt ALTER/DDL khi xuất. InnoDB đảm bảo dữ liệu được đọc tại một snapshot dù app vẫn có giao dịch ghi.

Chạy các cấp quyền sau trên VM bằng MySQL quản trị sau khi schema đã cài. Lưu kết quả mật khẩu riêng. SQLTools chỉ xem các bảng giao dịch cần thiết. Tài khoản backup riêng có quyền xem metadata trigger/routine để dump.

```sql
CREATE USER 'btl2_cloud_read'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT ON quan_net_btl2_vscode.DON_GOI_DICH_VU TO 'btl2_cloud_read'@'localhost';
GRANT SELECT ON quan_net_btl2_vscode.CHI_TIET_GOI_DICH_VU TO 'btl2_cloud_read'@'localhost';
GRANT SELECT ON quan_net_btl2_vscode.PHIEN_SU_DUNG TO 'btl2_cloud_read'@'localhost';
GRANT SELECT ON quan_net_btl2_vscode.BIEN_LAI_TIEN_MAY TO 'btl2_cloud_read'@'localhost';
GRANT SELECT ON quan_net_btl2_vscode.GIAO_DICH_VI TO 'btl2_cloud_read'@'localhost';
GRANT SELECT ON quan_net_btl2_vscode.MAY_TRAM TO 'btl2_cloud_read'@'localhost';
GRANT SELECT (MaTaiKhoan, TenDangNhap, MaNhomND, TrangThai) ON quan_net_btl2_vscode.TAI_KHOAN TO 'btl2_cloud_read'@'localhost';
GRANT SELECT (MaTaiKhoan, NgayDangKy, SoDuVi) ON quan_net_btl2_vscode.NGUOI_CHOI TO 'btl2_cloud_read'@'localhost';

CREATE USER 'btl2_cloud_backup'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, SHOW VIEW, TRIGGER ON quan_net_btl2_vscode.* TO 'btl2_cloud_backup'@'localhost';
GRANT SHOW_ROUTINE ON *.* TO 'btl2_cloud_backup'@'localhost';
```

## Trước mỗi buổi demo

Mở terminal riêng, thiết lập tunnel `ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:13326:127.0.0.1:3306 ubuntu@TEN-MIEN`. Trong SQLTools chọn server 127.0.0.1, port 13326, schema cloud, tài khoản chỉ đọc được cấp. Kiểm tra `SELECT DATABASE(), VERSION(), CURRENT_USER()`. So mã đơn vừa tạo bằng [SQL đọc đơn](../../database/demo/09b_web_chi_tiet_don.sql). Đóng tunnel sau phần cloud. MySQL vẫn kết nối qua loopback trên VM.

Thiết lập login path một lần với `mysql_config_editor set --login-path=btl2-cloud-backup --user=TEN_USER_BACKUP --password` và một path local `btl2-local-admin` tương tự. Nhập mật khẩu ở prompt. Chuẩn bị thư mục riêng ngoài repo. Hai lệnh từ gốc dự án sau khi tunnel hoạt động:

```bash
python3 scripts/demo_snapshot.py export --login-path btl2-cloud-backup --port 13326 --schema quan_net_btl2_vscode --output "$HOME/.btl2/snapshot-demo.zip"
python3 scripts/demo_snapshot.py restore "$HOME/.btl2/snapshot-demo.zip" --login-path btl2-local-admin --port 13317
```

Đổi tên tệp ở mỗi lần tải. Lệnh ghi UTC, MySQL version, phiên bản schema P3 + 02_members, số đối tượng và SHA-256 của SQL trong ZIP. Tệp chứa dữ liệu cùng hash đăng nhập, lưu cục bộ và chỉ nhập snapshot từ nguồn tin cậy. Restore dùng CREATE DATABASE trên schema mới, nhập đủ FK/chỉ mục/routine/trigger và đặt DEFINER về tài khoản quản trị local đã dùng để restore. Giữ tài khoản quản trị đó trên MySQL local. Runtime và lab cấp lại theo schema đích. Phiên đang mở ở thời điểm sao lưu giữ timestamp gốc, nên worker có thể kết thúc ngay khi chạy local nếu đã quá hạn. Khi cần tập với phiên mới, tạo phiên sau khi đã offline.

**Mỗi laptop demo độc lập.** Trước khi mất mạng, cài MySQL và dependency từ `apps/backend/requirements.lock`, tải snapshot, chạy restore. Nạp tệp cấu hình riêng mà restore in ra trong một shell mới, không dùng cấu hình cloud. Ví dụ Bash từ gốc repo:

```bash
set -a
. "$HOME/.btl2/TEN_SCHEMA.env"
set +a
apps/backend/.venv/bin/python apps/backend/run.py
```

Mở URL local và xem nhãn **Local** cùng UTC bản sao. Dùng port, schema, runtime hoặc lab trong tệp riêng khi thiết lập SQLTools. Kiểm tra đơn đã sao lưu, T2 và một CALL/SELECT hàm. Giữ mọi giao dịch demo offline trên schema vừa khôi phục.

**Một laptop làm máy chủ LAN.** Một máy restore và chạy Flask với `BACKEND_HOST=0.0.0.0` và `SESSION_COOKIE_SECURE=false` cho buổi demo HTTP trong LAN tin cậy. Chỉ mở cổng 5000 trong LAN. Các máy còn lại truy cập `http://IP-LAN:5000` bằng dữ liệu và tài khoản demo. SQLTools chạy ở máy chủ hoặc chuyển qua SSH tunnel LAN nếu đã cấu hình SSH. MySQL giữ kết nối loopback. Cả nhóm làm việc trên cùng một schema local, sao lưu tiếp từ cloud theo chiều cloud → laptop.

Đối chiếu lịch sử và giới hạn kiểm thử tại [kết quả nghiệm thu](../../evidence/final_verification/shared_20261202/README.md).

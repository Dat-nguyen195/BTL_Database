# Demo BTL2 Quản lý quán Net bằng MySQL trong VS Code

L09 · Nhóm 09 · Phần 1–2–3 theo mẫu Updated 10112026.

**Lịch thực hành L09** — thứ 3/8/2026, tiết 2-6, phòng BK.B6-702.

| Khi nào | Làm gì |
|---|---|
| **Cài lần đầu trên một máy hoặc môi trường luyện tập mới** | Chuẩn bị MySQL ở [mục 1](#1-chuẩn-bị-trước-buổi-học), chạy bộ cài và tạo tài khoản lab/runtime ở [mục 2](#2-cài-mới-hoàn-toàn-bằng-sql), rồi tạo hồ sơ SQLTools ở [mục 3](#3-kết-nối-sqltools-và-kiểm-tra). |
| **Mỗi lần bật lại máy hoặc bắt đầu buổi tập** | Kiểm tra container. Nếu đang dừng, khởi động lại container cũ rồi kết nối SQLTools bằng mật khẩu đang dùng. Xem [quy trình kết nối lại](#mỗi-lần-bật-lại-máy). |
| **Quên hoặc cần đổi mật khẩu lab** | Dùng tài khoản quản trị để đặt lại mật khẩu. Xem [cách đặt lại mật khẩu lab](#khi-nào-cần-đặt-lại-mật-khẩu-lab). |

## 1. Chuẩn bị trước buổi học

1. Giải nén ZIP. Trong VS Code chọn **File → Open Folder…**, mở đúng thư mục có `README.md`, `database/`, `apps/` và `scripts/` cùng cấp. Trong Explorer, bấm mở [scripts/run.sql](../../scripts/run.sql). Nếu chỉ thấy hai tệp SQL của cá nhân, hãy mở lại thư mục gốc.
2. Bấm **Extensions** (Ctrl+Shift+X), tìm **SQLTools** của mtxr và **SQLTools MySQL/MariaDB/TiDB**. Bấm **Install** cho cả hai, hoặc kiểm tra chúng hiện **Enabled**. SQLTools là cửa sổ gửi lệnh SQL, driver là phần giúp cửa sổ đó giao tiếp với MySQL. Nếu trình diễn web, cài thêm **Python** và **Python Debugger** của Microsoft.
3. **MySQL** là chương trình lưu dữ liệu và thực hiện SQL. **Schema** là bộ bảng và các đối tượng có chung một tên trong MySQL. **Container** là môi trường do Docker chạy riêng cho nhóm. `127.0.0.1` là địa chỉ máy bạn đang ngồi; **cổng** cho biết chương trình nào trên máy nhận kết nối. Trong **Terminal → New Terminal**, chạy:

   ```bash
   docker ps -a --format 'table {{.Names}}	{{.Status}}	{{.Ports}}'
   ```

   Nếu terminal báo không tìm thấy `docker`, chọn MySQL đã cài trực tiếp hoặc cài Docker và khởi động dịch vụ Docker trước khi tiếp tục. Nếu thấy container luyện tập đã tạo, dùng đúng tên của nó. Nếu trạng thái là **Exited**, chạy `docker start btl2-vscode-mysql`. Nếu thấy ánh xạ `127.0.0.1:13307->3306/tcp`, đó có thể là môi trường demo cũ. Xác nhận tên container và schema trước khi chọn. Nếu dùng MySQL cài trực tiếp, dùng cổng quản trị đã cung cấp (thường là 3306) và chuyển sang bước 5.
4. **Chỉ khi cần tạo container luyện tập mới**, mở Docker rồi chạy trong Bash (Linux, macOS hoặc WSL). Tại lời nhắc, **tự đặt mật khẩu root** cho MySQL mới, cất riêng để dùng lại.

   ```bash
   read -rsp 'Đặt mật khẩu MySQL root cho container mới: ' MYSQL_ROOT_PASSWORD
   echo
   export MYSQL_ROOT_PASSWORD
   docker run -d --name btl2-vscode-mysql -p 127.0.0.1:13317:3306 -e MYSQL_ROOT_PASSWORD mysql:8.4.13
   unset MYSQL_ROOT_PASSWORD
   docker port btl2-vscode-mysql 3306/tcp
   ```

   `docker port` phải in **127.0.0.1:13317** ở cấu hình trên. Trong `13317:3306`, VS Code đi vào **13317 trên máy**, Docker chuyển tiếp tới **3306 trong container**. Nếu host dùng cổng khác, thay 13317 trong các lệnh, hai kết nối SQLTools và cấu hình web. Nếu Docker báo trùng tên, kiểm tra container đã có ở bước 3.
5. **Trước khi cài lần đầu**, kiểm tra máy chủ đã sẵn sàng. Trong terminal chạy `mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p -e "SELECT VERSION();"`. Nhập mật khẩu **root** vừa đặt hoặc mật khẩu quản trị của MySQL có sẵn. Chỉ sang mục 2 khi thấy phiên bản. Nếu chưa có lệnh mysql trên máy hoặc root chỉ đăng nhập được từ trong container, chạy `docker exec -it btl2-vscode-mysql mysql -u root -p -e "SELECT VERSION();"` rồi dùng cách nạp trong container ở mục 2.

### Mỗi lần bật lại máy

1. Trong **Terminal VS Code**, xem trạng thái container luyện tập.

   ```bash
   docker ps -a --filter name=btl2-vscode-mysql
   ```

   Nếu trạng thái là **Exited**, chạy `docker start btl2-vscode-mysql`. Nếu đã thấy **Up**, chuyển sang bước 2. Dùng tên thực tế nếu bạn đã đặt tên khác khi tạo container. Khi cần kiểm tra cổng host, chạy `docker port btl2-vscode-mysql 3306/tcp`. Cấu hình mẫu trả về `127.0.0.1:13317`.

2. Chờ MySQL sẵn sàng rồi chọn **Connect** cho **BTL2 lab** hoặc **BTL2 runtime** trong SQLTools. Nhập **mật khẩu đã lưu của đúng tài khoản**. Khi kết nối được, chạy `SELECT VERSION(), DATABASE(), CURRENT_USER();`. Kiểm tra schema là `quan_net_btl2_vscode` và user khớp kết nối đã chọn. Nếu gặp **2003** hoặc **ECONNREFUSED**, đợi vài giây rồi kiểm tra lại trạng thái container và cổng host.

3. Bắt đầu demo. `docker start` mở lại môi trường với schema, dữ liệu mẫu và tài khoản đã tạo. Nếu đã xóa hồ sơ kết nối trong VS Code, tạo lại hồ sơ theo [mục 3](#3-kết-nối-sqltools-và-kiểm-tra) và dùng mật khẩu MySQL của tài khoản hiện có.

## 2. Cài mới hoàn toàn bằng SQL

**Chỉ làm khi cài lần đầu trên môi trường MySQL luyện tập mới.** Nếu đã cài schema và tạo tài khoản trên container này, dùng [quy trình kết nối lại](#mỗi-lần-bật-lại-máy). Hai lệnh nạp chạy từ thư mục gốc. Trên Windows, dùng **Command Prompt** cho cú pháp chuyển tệp vào lệnh bằng dấu `<`.

1. Trong terminal chạy lệnh dưới và nhập mật khẩu **root**. Bộ cài có `DELIMITER`, chỉ dẫn cho trình mysql biết một thủ tục gồm nhiều câu SQL kết thúc ở đâu. Dùng trình mysql trong terminal cho bước nạp.

   ```bash
   mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p --default-character-set=utf8mb4 --batch < scripts/run.sql
   ```

   [Công cụ tạo bộ cài](../../scripts/build_sql_bundles.py) ghép sẵn các tệp trong [database](../../database/). Khi chạy, bộ cài tạo schema, bảng, ràng buộc và chỉ mục, rồi tạo hàm, thủ tục và trigger (đoạn SQL MySQL tự chạy khi dữ liệu thay đổi). Cuối cùng, nó nạp [seed, tức dữ liệu mẫu](../../database/04_seed/) trong một giao dịch và `COMMIT` để lưu. **Dòng cuối cần thấy là `quan_net_btl2_vscode   23`.** Nếu báo schema đã có hoặc lỗi giữa chừng, dừng ở đây. Kiểm kê bản đã cài trước khi chọn môi trường mới; lệnh tạo bảng có thể đã được lưu dù bước nạp sau đó lỗi.
2. Khi đã thấy 23 bảng, chạy riêng [tệp cấp quyền](../../database/00_bootstrap/01_vscode_accounts.sql) và nhập lại mật khẩu **root**.

   ```bash
   mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p --default-character-set=utf8mb4 --batch < database/00_bootstrap/01_vscode_accounts.sql
   ```

   Nếu dùng trình mysql bên trong container ở mục 1, dùng đường chạy Bash dưới đây cho bước 1. Khi thấy 23 bảng, thực hiện bước 2 theo cùng cách bằng lệnh thứ hai. Lệnh dùng mật khẩu root đã đặt khi tạo container.

   ```bash
   docker exec -i btl2-vscode-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -u root --default-character-set=utf8mb4 --batch' < scripts/run.sql
   # Khi lệnh trên đã trả 23 bảng:
   docker exec -i btl2-vscode-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -u root --default-character-set=utf8mb4 --batch' < database/00_bootstrap/01_vscode_accounts.sql
   ```

3. Trong kết quả cấp quyền, tìm cột **user** và **generated password** trên **cùng hàng**. MySQL tự sinh hai mật khẩu khác nhau. Lưu riêng từng cặp rồi đóng terminal chứa kết quả. Trong bảng dưới, phần trong ngoặc nhọn mô tả giá trị cần lấy.

   | Tài khoản | Dùng ở đâu | Mật khẩu cần nhập |
   |---|---|---|
   | Quản trị `root` | Dựng schema và cấp quyền | Mật khẩu do bạn đặt ở mục 1 hoặc do quản trị máy cung cấp |
   | Runtime `quan_net_vscode_app` | SQLTools đọc dữ liệu, gọi thủ tục/hàm; Flask kết nối bằng user này | ⟨generated password của dòng quan_net_vscode_app⟩ |
   | Lab `quan_net_vscode_lab` | SQLTools cho phép thử ghi trực tiếp trên các bảng luyện tập đã cấp quyền | ⟨generated password của dòng quan_net_vscode_lab⟩ |

## 3. Kết nối SQLTools và kiểm tra

1. Trong thanh bên **SQLTools → Connections**, chọn kết nối mẫu nếu khớp máy. Nếu cần tạo mới, nhấn **Ctrl+Shift+P → SQLTools Management: Add New Connection → MySQL**. Tạo lần lượt hai cấu hình:

   | Trường | Kết nối để đọc và gọi | Kết nối để thử ghi |
   |---|---|---|
   | Connection name | BTL2 runtime | BTL2 lab |
   | Server / host | 127.0.0.1 | 127.0.0.1 |
   | Port | Cổng host vừa xác minh | Cùng cổng host |
   | Database | quan_net_btl2_vscode | quan_net_btl2_vscode |
   | Username | quan_net_vscode_app | quan_net_vscode_lab |
   | Password | Hỏi khi kết nối, dán mật khẩu dòng app | Hỏi khi kết nối, dán mật khẩu dòng lab |

2. Bấm **Test Connection** nếu có, **Save Connection**, rồi chọn **Connect**. Lần lượt kích hoạt từng kết nối. Mở [01_metadata.sql](../../database/demo/01_metadata.sql), bôi đen câu đầu hoặc chạy `SELECT DATABASE(), CURRENT_USER();`. Nhấn **Ctrl+E rồi Ctrl+E**. Tên schema phải là `quan_net_btl2_vscode`, danh tính lần lượt là `quan_net_vscode_app@%` và `quan_net_vscode_lab@%` với bộ cấp quyền chuẩn. Đọc tiếp các câu đếm để thấy **23 bảng, 36 CHECK** (điều kiện MySQL kiểm khi ghi). Xem tên kết nối ở thanh trạng thái trước khi đổi tệp.
3. **Run Selected Query** gửi phần đang bôi đen tới MySQL. Chọn trọn câu đến dấu `;`, hoặc chọn nhiều câu nếu muốn chúng chạy cùng lượt. Khi SQLTools hiện hai nút phía trên khối, **Select block** chỉ tô vùng SQL để xem hoặc chỉnh phần chọn. **Run on active connection** gửi toàn bộ khối đó đến kết nối đang hoạt động. Khi có nhiều SELECT, mở từng tab trong cửa sổ **multiple query results**; mỗi tab ứng với một kết quả theo thứ tự gửi.
4. **Tập một ca đúng.** Chọn **BTL2 lab**, mở [06_trigger_t2.sql](../../database/demo/06_trigger_t2.sql). Kiểm tra trước `SELECT COUNT(*) FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2';` bằng 0. Bôi đen từ `START TRANSACTION` đến hết **hai SELECT sau ROLLBACK**, chạy **Run Selected Query một lần**. Giao dịch giữ các thay đổi trên cùng phiên MySQL. Trong các tab kết quả trung gian, đầu đơn đi từ **0 → 30.000 → 45.000 → 0**. Sau DELETE vẫn có một hàng đầu đơn tổng 0. Sau `ROLLBACK` (hoàn tác cả giao dịch), hai SELECT cuối đều trả **0 hàng**. Chạy lại câu COUNT và kiểm tra bằng 0. Nếu dừng giữa chừng, chạy `ROLLBACK;` ở chính phiên còn mở. Nếu driver không gửi được nhiều câu cùng lượt, dùng lệnh mysql một phiên ở cuối mục 4.
5. **Tập một ca bị chặn.** Vẫn dùng lab, mở [06b_trigger_t2_sai.sql](../../database/demo/06b_trigger_t2_sai.sql). Chọn dòng **3–4** để thấy đầu đơn DH_P12_01 tổng **52.000**, DV01 số lượng **1**. Chọn **riêng dòng 7** (UPDATE thành 2). Phải thấy **60011 IMMUTABLE_DOCUMENT**. Chọn dòng **10–11** để xác nhận DV01 vẫn 1, tổng vẫn 52.000. Thử riêng INSERT dòng 6 hoặc DELETE dòng 8 rồi đọc lại. Nếu gửi cả tệp, khối dừng ở INSERT bị chặn đầu tiên; các câu sau, kể cả SELECT đối chiếu, chưa chạy.

## 4. Trình bày Phần 1–2

Chọn [hướng dẫn theo tên thành viên](README.md) để biết chính xác câu nào cần chạy và trang PDF nào cần mở.

| Rubric | File và trình tự | Kỳ vọng và cách chạy lại |
|---|---|---|
| 1.1 | `database/demo/01_metadata.sql`, `01b_check_sai.sql` bằng lab | 23 bảng, 36 CHECK. UPDATE sai trạng thái mã 3819, sai FK trả SQLSTATE 23000 (lab 1216 và owner 1452 ở lượt 8.0.46); runtime thiếu UPDATE trả 1142. M01 giữ nguyên. |
| 1.2 | `02_chi_muc.sql` | Năm cặp kế hoạch có/không cho dùng một chỉ mục thật, không đổi schema. Seed ít dòng có thể vẫn chọn quét. Dùng kết quả 30.000 dòng trong PDF để giải thích hiệu năng. |
| 1.3 | `03_du_lieu_truy_van.sql`, rồi `database/05_queries/01_operations.sql` và `02_reports.sql` | 5 truy vấn độc lập. Q04 có TK03 1 ca/5 giờ, Q05 có TK09 250.000đ. Chạy lại được. |
| 2.1 | `04_khu_vuc.sql` từng CALL và SELECT; `04b_khu_vuc_sai.sql` | KVSQL09 ban đầu chưa có. Thêm, sửa, xóa. Tạm dừng sau thêm để thử trùng mã 60009. Mã không có 60002, KV01 có phụ thuộc 60015. Nếu dừng giữa chừng, kiểm tra KVSQL09 rồi gọi xóa chính mã đó. |
| 2.2 T1 | `05_trigger_t1.sql` nguyên khối qua SQLTools với lab; `05b_trigger_t1_sai.sql` từng câu qua SQLTools | Biên lai nháp thêm, sửa, xóa được. BL_P12_01 đã trả bị chặn UPDATE/DELETE 60011. Batch nháp rollback, mã BL_SQL_T1/P_SQL_T1 tái sử dụng được. |
| 2.2 T2 | `06_trigger_t2.sql` nguyên khối qua SQLTools với lab; `06b_trigger_t2_sai.sql` từng câu qua SQLTools | Đầu đơn và chi tiết thể hiện 0 → 30.000 → 45.000 → 0. Batch rollback nên DH_SQL_T2 biến mất. Đơn DH_P12_01 chặn cả ba thao tác với 60011, dữ liệu đầu đơn/dòng giữ nguyên. |
| 2.3 | `07_bao_cao.sql`, `07b_bao_cao_sai.sql` | Thu ròng 67.000, 50.000, 0 trên seed. Tồn DV02 đủ, DV04 sắp hết, DV05 hết. Ngày đảo, 32 ngày và ngưỡng âm nhận 60001. |
| 2.4 | `08_ham.sql` | Chi ví TK02 = 15.000, DH_P12_01 = 52.000. Mã không có trả NULL. |


Nếu driver không chạy trọn khối giao dịch trong SQLTools, dùng Terminal VS Code ở gốc repo. Nhập mật khẩu **lab**. Lệnh in các bảng theo thứ tự, trên cùng một phiên. Với T1, thay tên tệp bằng `05_trigger_t1.sql`.

```bash
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u quan_net_vscode_lab -p --database=quan_net_btl2_vscode --default-character-set=utf8mb4 --batch --table < database/demo/06_trigger_t2.sql
```

## 5. Chạy web bằng nút VS Code và đối chiếu A/B/C

1. Tạo môi trường và cài dependency đã khóa. Linux/macOS:

   ```bash
   python3 -m venv apps/backend/.venv
   apps/backend/.venv/bin/python -m pip install -r apps/backend/requirements.lock
   ```

   Windows dùng `py -3.12 -m venv apps/backend/.venv` và `apps\backend\.venv\Scripts\python.exe -m pip install -r apps\backend\requirements.lock`.
2. Sao chép `.env.example` thành `.env` nếu chưa có. Cập nhật `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` theo **runtime** bên trên. Dùng chuỗi bí mật mới cho `SECRET_KEY`, ví dụ sinh bằng `python -c "import secrets; print(secrets.token_hex(32))"`. Nếu repo đang dùng `.env` của demo chính, chuẩn bị cửa sổ VS Code từ bản giải nén riêng với `.env` luyện tập.
3. Trong Command Palette chọn **Python: Select Interpreter** và trỏ tới Python của `apps/backend/.venv`. Mở **Run and Debug**, chọn **BTL2: Chạy web (schema đã cài)** rồi bấm nút xanh hoặc F5. VS Code chạy `apps/backend/run.py` với đúng `.env`, schema phải được cài trước. Mở **http://127.0.0.1:5000**. Đăng nhập ứng dụng bằng tài khoản seed `admin` / `MatKhau123!`. Giữ web chạy trong suốt demo.
   Để kiểm tra **kết nối thật của Flask** ngay trong VS Code, mở [db.py](../../apps/backend/src/db.py). Bấm lề trái ở dòng `cursor = conn.cursor()` trong `get_db_connection` để đặt điểm dừng. Tải lại một màn hình có đọc dữ liệu. Khi F5 dừng ở đó, mở **Debug Console**, nhập `(conn.database, conn.server_host, conn.server_port, conn.user)`. Đối chiếu tên schema/user với `SELECT DATABASE(), CURRENT_USER();` trong SQLTools và host/port với profile runtime. Gỡ điểm dừng rồi nhấn **F5** để trình duyệt nhận kết quả. Cách này cũng phát hiện một phiên Flask cũ còn dùng cấu hình trước khi đổi .env.

4. Mở `database/demo/09_web_doi_chieu.sql` trong VS Code với kết nối runtime cùng schema. Bôi đen từng khối liên quan.

| Luồng web | Người phụ trách | Thao tác và đối chiếu |
|---|---|---|
| A | [Nguyễn Minh Đạt (2410694)](Huong_dan_demo_Nguyen_Minh_Dat.md) | Vào **Quản lý khu vực**. Chọn tải danh sách → thêm KVWEB09 → đổi tên/vị trí → xóa. Chạy SELECT trước và sau mỗi bước. Thử xóa KV01 để thấy lỗi phụ thuộc. |
| B | [Nguyễn Thành Đạt (2410709)](Huong_dan_demo_Nguyen_Thanh_Dat.md) | Tạo đơn tại quầy có DV01 ×1. Giao diện tự mở **Chi tiết đơn dịch vụ** của đơn mới. Dùng mã hiển thị để thay cả hai chỗ `MA_DON_TU_WEB` trong câu SQL. Thêm DV02 ×2, sửa ×1, xóa dòng DV02. Mỗi lần đọc cả hai bảng và so thứ tự tổng 15.000 → 39.000 → 27.000 → 15.000 cùng số lượng, giá và thành tiền từng dòng. Tiếp nhận đơn rồi thử thêm hoặc sửa, xem lỗi và đọc lại hai bảng. |
| C | [Nguyễn Phúc Bảo Đạt (2410696)](Huong_dan_demo_Nguyen_Phuc_Bao_Dat.md) | Vào **Báo cáo**, chọn doanh thu theo ngày, chọn 20–22/10/2026. Dùng đúng câu CALL trong file 09. Đối chiếu mỗi ngày theo năm cột Ngày, Thu tiền máy, Thu dịch vụ, Hoàn dịch vụ, Doanh thu ròng. Ngày 01–31/10 hợp lệ, ngày 01/10–01/11 bị từ chối. |

## 6. Xử lý lỗi và tổng duyệt

| Dấu hiệu | Làm gì tiếp theo |
|---|---|
| 2003 / ECONNREFUSED | Chưa kết nối được tới máy chủ. Đọc lại `docker ps`, `docker port`, host và cổng phía máy. Chạy lại phép thử phiên bản ở mục 1. |
| 1045 / Access denied | Đã đến MySQL. Kiểm tra đúng tài khoản, host được cấp quyền và mật khẩu của đúng dòng. `using password: NO` nghĩa là client không gửi mật khẩu. `YES` nghĩa là đã gửi; giá trị đó vẫn có thể sai. Ngắt kết nối SQLTools, bật hỏi mật khẩu rồi kết nối lại. |
| 1142 khi thử UPDATE | Đọc `CURRENT_USER()`. Chọn lab cho bài ghi. Runtime dùng cho đọc/CALL và web. |
| Không tìm thấy schema hoặc thủ tục | Đối chiếu kết quả cài đặt ở mục 2 rồi chạy `SELECT DATABASE();` trên đúng kết nối. |
| Flask báo cổng đã dùng | Dừng phiên Flask mình đã mở hoặc đổi `BACKEND_PORT` trong .env, khởi động lại F5 và mở cổng mới. |

### Khi nào cần đặt lại mật khẩu lab

Dùng quy trình này khi **quên mật khẩu của tài khoản lab đã tạo** hoặc cần thay mật khẩu đã chia sẻ. Khi gặp **1045**, thử lại đúng username và mật khẩu lab hiện tại trước. Với **2003**, kiểm tra container và cổng theo [quy trình kết nối lại](#mỗi-lần-bật-lại-máy).

Trên đúng máy luyện tập, mở Terminal và đăng nhập bằng `mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p`. Nhập mật khẩu **root**. Nếu root chỉ vào được trong container, dùng `docker exec -it btl2-vscode-mysql mysql -u root -p`. Ở dấu nhắc `mysql>`, kiểm tra tên tài khoản và host trước.

```sql
SELECT User, Host FROM mysql.user WHERE User='quan_net_vscode_lab';
```

Với tài khoản chuẩn có `Host = %`, chạy lệnh sau để sinh mật khẩu mới. Nếu truy vấn trả rỗng, kiểm tra lại máy chủ và bước tạo tài khoản ở [mục 2](#2-cài-mới-hoàn-toàn-bằng-sql).

```sql
ALTER USER 'quan_net_vscode_lab'@'%' IDENTIFIED BY RANDOM PASSWORD;
```

Nếu tài khoản được tạo với host khác, dùng đúng host trong kết quả `SELECT`. Lưu riêng giá trị ở cột **generated password**, ngắt rồi kết nối lại **BTL2 lab** và nhập **mật khẩu lab mới**. Sau đó chạy `SELECT DATABASE(), CURRENT_USER();` để kiểm tra.

Đối chiếu [minh chứng SQLTools đã lưu](../../evidence/dbms/vscode_20261121/README.md) khi cần xem màn hình nhiều kết quả hoặc lỗi. Khi đã xong ca đúng và ca bị chặn, dùng [runbook tổng duyệt](runbook.md) để bàn giao cho người tiếp theo.

### Nâng cấp một bản sao DB cũ

Ví dụ Bash dưới đây sao lưu `TEN_DB_CU` rồi phục hồi vào schema mới `quan_net_btl2_ban_sao`. Thay tên nguồn bằng database BTL2 cũ. Bản cũ cần đủ trigger T2. File backup ở thư mục cá nhân vì có dữ liệu và hash mật khẩu. Dừng web đang dùng bản sao trước khi nâng cấp.

```bash
umask 077
mysqldump --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p \
  --single-transaction --no-tablespaces --routines --triggers TEN_DB_CU > ~/btl2-backup.sql
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p \
  -e "CREATE DATABASE quan_net_btl2_ban_sao CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs"
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p \
  --database=quan_net_btl2_ban_sao --batch < ~/btl2-backup.sql
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p \
  --database=quan_net_btl2_ban_sao -e "SELECT DATABASE();"
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p --default-character-set=utf8mb4 \
  --database=quan_net_btl2_ban_sao --batch < database/migrations/01_p3_upgrade.sql
```

Chạy từng lệnh và dừng nếu thoát lỗi. Lệnh dump chọn đúng một schema và không dùng `--databases` để file phục hồi vào đích đã chọn. Giữ schema gốc và tài khoản definer hiện hành. Nếu cần chạy web trên bản sao, tạo runtime riêng sau khi kiểm tra quyền và cập nhật `.env` của cửa sổ luyện tập.

File thêm JSON `YeuCauTao` nếu thiếu và thay hai procedure liên quan. Chạy lần hai được. Kết quả DDL đã thực thi có thể tồn tại nếu lỗi giữa file. Sửa lỗi rồi chạy lại cả file. Quyền SELECT/EXECUTE cấp ở mức schema được giữ. Nếu user cũ chỉ có GRANT theo procedure, kiểm tra lại quyền trên hai procedure vừa tạo. Nâng cấp giữ nguyên dữ liệu seed. Đơn cũ chưa có dấu vết giữ NULL đến lần sửa đầu qua web. Trước lần sửa, dữ liệu dòng hiện có được dùng làm dấu vết. Giới hạn doanh thu là 31 ngày lịch gồm cả hai đầu.

## Quyền web và xử lý lỗi

| Thao tác | Quản lý | Thu ngân | Pha chế | Hội viên |
|---|---|---|---|---|
| Khu vực | Được | Từ chối | Từ chối | Từ chối |
| Xem đơn | Tất cả | Tất cả | Tất cả | Của mình |
| Sửa dòng đơn mới, chưa trả | Được | Được | Từ chối | Từ chối |
| Tiếp nhận đơn | Được | Được | Được | Từ chối |
| Tạo phiếu kho nháp | Được | Được | Từ chối | Từ chối |
| Ghi sổ kho | Được | Từ chối | Từ chối | Từ chối |
| Doanh thu ngày | Được | Từ chối | Từ chối | Từ chối |
| Báo cáo tồn kho | Được | Được | Từ chối | Từ chối |

Tài khoản web mẫu admin, cashier1, barista, player1 có mật khẩu seed MatKhau123!. Runtime/app là tài khoản Flask kết nối MySQL. Lab dùng thực hành DML trong SQLTools.

HTTP 403 FORBIDDEN cần kiểm tra vai trò/chủ sở hữu. HTTP 409 INVALID_STATE cần đọc lại trạng thái đơn và dùng đơn mới để thử sửa. MySQL 60011 IMMUTABLE_DOCUMENT do trigger từ chối chứng từ khóa. HTTP 503 DATABASE_UNAVAILABLE cần kiểm tra MySQL, cổng, runtime, mật khẩu và schema trong .env. Nếu trình duyệt mất kết nối Flask, kiểm tra tiến trình backend và URL. Thông báo nằm gần thao tác vừa bấm.

## Đổi mật khẩu runtime và web

Khi quên hoặc lộ mật khẩu runtime, quản trị MySQL kiểm tra User và Host, rồi chạy ALTER USER 'quan_net_vscode_app'@'%' IDENTIFIED BY RANDOM PASSWORD;. Cất mật khẩu mới, cập nhật DB_PASSWORD trong .env riêng và kết nối SQLTools runtime. Dừng rồi chạy lại Flask. Khi đổi lab, cập nhật kết nối SQLTools lab theo mục đặt lại mật khẩu ở trên. Mật khẩu web thuộc TAI_KHOAN, quản trị cập nhật hash Werkzeug của đúng tài khoản rồi đăng nhập lại.

Minh chứng ngày 29/11 dùng instance riêng 14329. Cấu hình Docker mẫu là btl2-vscode-mysql, host 13317 → container 3306. Mỗi máy kiểm tra docker ps -a, docker port btl2-vscode-mysql 3306/tcp và SELECT VERSION() trước khi kết nối. Container khởi động lại với volume cũ dùng lại tài khoản và dữ liệu đã tạo.

## Cloud và tập offline

Xem quy trình cài Oracle một lần, SQLTools qua SSH, xuất và khôi phục trước buổi demo trong [Oracle Cloud và demo offline](Oracle_Cloud_va_offline.md). CSDL online dùng dữ liệu demo và thông tin đăng nhập riêng. Mỗi máy hoặc máy chủ LAN phải kiểm tra schema sau restore.
## Chạy laptop làm máy chủ demo cho nhóm

Dùng hai thao tác VS Code để bật hoặc tắt link HTTPS có xác minh email. Xem [kịch bản laptop Nguyễn Thành Đạt, trình duyệt và SQLTools](Laptop_server_demo.md).

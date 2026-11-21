# Demo BTL2 Quản lý quán Net bằng MySQL trong VS Code

L09 · Nhóm 09 · Phần 1–2–3 theo mẫu Updated 10112026.

## 1. Chuẩn bị trước buổi học

1. Giải nén gói. Trong VS Code chọn **File → Open Folder…**, mở thư mục có `apps/`, `database/` và `scripts/`. Dùng **Terminal → New Terminal** tại thư mục đó.
2. Cài **SQLTools** (`mtxr.sqltools`), **SQLTools MySQL/MariaDB/TiDB** (`mtxr.sqltools-driver-mysql`), **Python** và **Python Debugger**. Máy tổng duyệt dùng SQLTools **0.28.6**, driver **0.6.7** và MySQL **8.4.13**.
3. Chọn một MySQL đang chạy. Nếu máy chưa có, cài MySQL hoặc mở container local riêng. Ví dụ Linux/macOS Bash, nhập mật khẩu quản trị riêng khi được hỏi:

   ```bash
   read -rsp 'MySQL root password (mới): ' MYSQL_ROOT_PASSWORD
   printf '\n'
   export MYSQL_ROOT_PASSWORD
   docker run -d --name btl2-vscode-mysql -p 127.0.0.1:13317:3306 \
     -e MYSQL_ROOT_PASSWORD mysql:8.4.13
   unset MYSQL_ROOT_PASSWORD
   ```

   Trên MySQL có sẵn, xem cổng thật của máy. `13317` ở dưới là ví dụ cho container luyện tập. `13307` thường là cổng demo cũ của repo và `3306` thường là cổng MySQL cài trực tiếp. Trình duyệt dùng cổng **5000**.
4. Cần lệnh `mysql` trên máy nếu kết nối qua TCP. Kiểm tra sẵn sàng và đúng phiên bản bằng:

   ```bash
   mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p -e "SELECT VERSION();"
   ```

   Nếu không có mysql client cục bộ và đã mở container ở bước 3, vào `docker exec -it btl2-vscode-mysql mysql -u root -p` để kiểm tra. Cách chạy file qua container ở mục 2. Với MySQL cài sẵn, thay `root` bằng tài khoản cài đặt đủ quyền.

## 2. Cài mới hoàn toàn bằng SQL

Chạy hai lệnh trong Terminal của VS Code. Hai file dùng schema mới `quan_net_btl2_vscode`. Lệnh tạo database báo lỗi nếu schema đó đã có. Chọn schema mới khác bằng cách sửa **hai dòng CREATE DATABASE/USE** trong bản sao `scripts/run.sql` và sửa cùng tên trong bản sao file cấp quyền. Tên user MySQL có phạm vi toàn server. Chọn tên user khác nếu đã có hai user ví dụ.

```bash
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p --default-character-set=utf8mb4 --batch < scripts/run.sql
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p --default-character-set=utf8mb4 --batch < database/00_bootstrap/01_vscode_accounts.sql
```

- Chỉ chạy lệnh thứ hai sau khi lệnh đầu trả về `quan_net_btl2_vscode` và `23`. File cài dựng schema, PK/FK/CHECK, năm chỉ mục demo, routines và trigger rồi nạp toàn bộ seed trong một giao dịch. File cấp quyền tạo hai mật khẩu ngẫu nhiên. Sao chép riêng giá trị ở cột `generated password` ứng với từng user. Đóng terminal chứa mật khẩu sau khi cấu hình xong.
- Trên Windows PowerShell, mở **Command Prompt** từ danh sách profile Terminal rồi chạy hai lệnh trên với đường dẫn Windows. Nếu dùng container ở mục 1 và máy host thiếu client, có thể chuyển file vào stdin của client trong container. Ví dụ Bash đọc mật khẩu từ cấu hình có sẵn bên trong container:

  ```bash
  docker exec -i btl2-vscode-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -u root --default-character-set=utf8mb4 --batch' < scripts/run.sql
  ```

  Dùng cùng lệnh với file cấp quyền. Giữ `-i` để truyền nội dung file vào container.
- Luôn xem lỗi đầu tiên và mã thoát. Chạy batch **không có `--force`**. DDL MySQL tự commit nên có thể để lại đối tượng đã tạo khi một câu sau lỗi. Nếu lỗi trong seed, kết nối batch đóng và rollback phần seed chưa commit. Kiểm kê schema và chỉ xóa bản luyện tập lỗi đã xác định đúng tên, hoặc chọn tên mới rồi chạy lại. File cấp quyền có thể đã tạo một user trước khi lỗi. Kiểm tra `SHOW GRANTS` và hoàn thành câu còn thiếu hoặc tạo cặp user mới cho bản luyện tập.

| Tài khoản MySQL | Dùng cho | Quyền |
|---|---|---|
| Quản trị/cài đặt | Tạo schema, routine, trigger, cấp quyền và nâng cấp | Quyền DDL/GRANT thích hợp. Giữ tài khoản định nghĩa routine và trigger còn hiệu lực |
| `quan_net_vscode_app` | Web và kết nối SQLTools đọc/gọi routine | SELECT/EXECUTE và INSERT giới hạn bốn bảng nháp |
| `quan_net_vscode_lab` | SQLTools thực hành CHECK/FK/T1/T2 | SELECT/EXECUTE cùng DML trên bảng dùng trong ca luyện tập, chỉ trong schema này |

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

## 3. Kết nối SQLTools và kiểm tra

1. Mở Command Palette (**Ctrl+Shift+P**, macOS **Cmd+Shift+P**). Chọn **SQLTools Management: Add New Connection** và driver **MySQL**. Đặt tên như **BTL2 runtime** hoặc **BTL2 lab**. Điền **Server** `127.0.0.1`, **Port** `13317`, **Database** `quan_net_btl2_vscode`, **Username** theo bảng trên. Thay các giá trị nếu máy dùng host, cổng hoặc schema khác.
2. Chọn hỏi mật khẩu khi kết nối (`askForPassword`) rồi lưu ở **User Settings**. Nếu cần chỉnh tay, dùng **Preferences: Open User Settings (JSON)**. Mật khẩu web nằm trong `.env` bỏ qua bởi Git. Giữ cấu hình máy và mật khẩu ngoài `.vscode/settings.json`, ảnh, log và ZIP.
3. Gọi **SQLTools: Connect** rồi chọn đúng kết nối. Tên đang hoạt động hiện ở thanh trạng thái. Mở `database/demo/01_metadata.sql`. Bôi đen câu muốn chạy, dùng **SQLTools Connection: Run Selected Query** hoặc nhấn nối tiếp **Ctrl+E, Ctrl+E** (macOS **Cmd+E, Cmd+E**). Khi chọn nhiều câu, xem từng tab trong cửa sổ *multiple query results*.
4. Qua kết nối runtime, kiểm tra câu đầu có đúng MySQL, schema và user. Kiểm tra `23` bảng, `36` CHECK. `SHOW TRIGGERS` cần quyền TRIGGER để xem đủ metadata. Quản trị chạy câu đó trong CLI nếu runtime không thấy hàng. Kiểm tra cột và đối tượng bằng `SHOW COLUMNS FROM DON_GOI_DICH_VU LIKE 'YeuCauTao'`, `SHOW PROCEDURE STATUS WHERE Db=DATABASE()` và `SHOW FUNCTION STATUS WHERE Db=DATABASE()`.
5. Dùng mysql CLI cho file định nghĩa có `DELIMITER`, bộ cài, migration và hai bài demo có giao dịch. Thao tác SQLTools phù hợp cho SELECT, CALL và câu DML lỗi chạy riêng. Xem bảng kỹ thuật ở mục 6.

## 4. Trình bày Phần 1–2

Với ca đúng SELECT/CALL, chọn khối hoặc từng câu theo bảng. Với file tên có `b_`, chọn từng câu cố ý sai và đọc lỗi. Sau mỗi lỗi chạy lại câu SELECT bên cạnh để biết dữ liệu còn nguyên. Báo cáo gửi kèm ảnh, SQL và bộ đo chỉ mục trên 30.000 dòng mỗi bảng.

| Rubric | File và trình tự | Kỳ vọng và cách chạy lại |
|---|---|---|
| 1.1 | `database/demo/01_metadata.sql`, `01b_check_sai.sql` bằng lab | 23 bảng, 36 CHECK. UPDATE sai trạng thái mã 3819, sai FK mã 1452. M01 giữ nguyên. |
| 1.2 | `02_chi_muc.sql` | Năm cặp kế hoạch có/không cho dùng một chỉ mục thật, không đổi schema. Seed ít dòng có thể vẫn chọn quét. Dùng kết quả 30.000 dòng trong PDF để giải thích hiệu năng. |
| 1.3 | `03_du_lieu_truy_van.sql`, rồi `database/05_queries/01_operations.sql` và `02_reports.sql` | 5 truy vấn độc lập. Q04 có TK03 1 ca/5 giờ, Q05 có TK09 250.000đ. Chạy lại được. |
| 2.1 | `04_khu_vuc.sql` từng CALL và SELECT; `04b_khu_vuc_sai.sql` | KVSQL09 ban đầu chưa có. Thêm, sửa, xóa. Tạm dừng sau thêm để thử trùng mã 60009. Mã không có 60002, KV01 có phụ thuộc 60015. Nếu dừng giữa chừng, kiểm tra KVSQL09 rồi gọi xóa chính mã đó. |
| 2.2 T1 | `05_trigger_t1.sql` trong một batch CLI với lab; `05b_trigger_t1_sai.sql` từng câu qua SQLTools | Biên lai nháp thêm, sửa, xóa được. BL_P12_01 đã trả bị chặn UPDATE/DELETE 60011. Batch nháp rollback, mã BL_SQL_T1/P_SQL_T1 tái sử dụng được. |
| 2.2 T2 | `06_trigger_t2.sql` trong một batch CLI với lab; `06b_trigger_t2_sai.sql` từng câu qua SQLTools | Đầu đơn và chi tiết thể hiện 0 → 30.000 → 45.000 → 0. Batch rollback nên DH_SQL_T2 biến mất. Đơn DH_P12_01 chặn cả ba thao tác với 60011, dữ liệu đầu đơn/dòng giữ nguyên. |
| 2.3 | `07_bao_cao.sql`, `07b_bao_cao_sai.sql` | Thu ròng 67.000, 50.000, 0 trên seed. Tồn DV02 đủ, DV04 sắp hết, DV05 hết. Ngày đảo, 32 ngày và ngưỡng âm nhận 60001. |
| 2.4 | `08_ham.sql` | Chi ví TK02 = 15.000, DH_P12_01 = 52.000. Mã không có trả NULL. |

Ví dụ chạy T2 trong Terminal VS Code. Với T1 thay tên file bằng `05_trigger_t1.sql`.

```bash
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u quan_net_vscode_lab -p \
  --database=quan_net_btl2_vscode --default-character-set=utf8mb4 --batch < database/demo/06_trigger_t2.sql
```

Nếu demo tạo bản ghi ghi dở ở A hoặc 2.1, dọn đúng khu vực bằng procedure. Đơn nháp hoặc đã tiếp nhận tạo qua web nên giữ trong schema luyện tập tới khi kết thúc. Khi cần seed lại, chuyển web sang một schema luyện tập sạch. Nếu bỏ hẳn schema luyện tập, quản trị kiểm tra tên và backup trước khi thực hiện `DROP DATABASE` cho đúng schema đó và xóa đúng user chuyên dùng của nó.

## 5. Chạy web bằng nút VS Code và đối chiếu A/B/C

1. Tạo môi trường và cài dependency đã khóa. Linux/macOS:

   ```bash
   python3 -m venv apps/backend/.venv
   apps/backend/.venv/bin/python -m pip install -r apps/backend/requirements.lock
   ```

   Windows dùng `py -3.12 -m venv apps/backend/.venv` và `apps\backend\.venv\Scripts\python.exe -m pip install -r apps\backend\requirements.lock`.
2. Sao chép `.env.example` thành `.env` nếu chưa có. Cập nhật `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` theo **runtime** bên trên. Dùng chuỗi bí mật mới cho `SECRET_KEY`, ví dụ sinh bằng `python -c "import secrets; print(secrets.token_hex(32))"`. Nếu repo đang dùng `.env` của demo chính, chuẩn bị cửa sổ VS Code từ bản giải nén riêng với `.env` luyện tập.
3. Trong Command Palette chọn **Python: Select Interpreter** và trỏ tới Python của `apps/backend/.venv`. Mở **Run and Debug**, chọn **BTL2: Chạy web (schema đã cài)** rồi bấm nút xanh hoặc F5. VS Code chạy `apps/backend/run.py` với đúng `.env`, schema phải được cài trước. Mở **http://127.0.0.1:5000**. Đăng nhập ứng dụng bằng tài khoản seed `admin` / `MatKhau123!`. Giữ web chạy trong suốt demo.
4. Mở `database/demo/09_web_doi_chieu.sql` trong VS Code với kết nối runtime cùng schema. Bôi đen từng khối liên quan.

| Luồng web | Thao tác và đối chiếu |
|---|---|
| A | Vào **Quản lý khu vực**. Chọn tải danh sách → thêm KVWEB09 → đổi tên/vị trí → xóa. Chạy SELECT trước và sau mỗi bước. Thử xóa KV01 để thấy lỗi phụ thuộc. |
| B | Tạo đơn tại quầy có DV01 ×1. Sao chép mã đơn sang **Chi tiết đơn** và thay cả hai chỗ `MA_DON_TU_WEB` trong câu SQL. Thêm DV02 ×2, sửa ×1, xóa dòng DV02. Mỗi lần đọc cả hai bảng và so thứ tự tổng 15.000 → 39.000 → 27.000 → 15.000 cùng số lượng, giá và thành tiền từng dòng. Tiếp nhận đơn rồi thử thêm hoặc sửa, xem lỗi và đọc lại hai bảng. |
| C | Vào **Báo cáo**, chọn doanh thu theo ngày, chọn 20–22/10/2026. Dùng đúng câu CALL trong file 09. Đối chiếu mỗi ngày theo năm cột Ngày, Thu tiền máy, Thu dịch vụ, Hoàn dịch vụ, Doanh thu ròng. Ngày 01–31/10 hợp lệ, ngày 01/10–01/11 bị từ chối. |

## 6. Xử lý lỗi và tổng duyệt

- **ECONNREFUSED**: kiểm tra server đã chạy, cổng host và cổng trong kết nối. **Access denied**: kiểm tra đúng user, mật khẩu/hộp nhập mật khẩu và host của MySQL account. **Unknown database**: chạy bộ cài trên đúng server rồi chọn đúng tên.
- Nếu `root` nhận lỗi **1045** qua TCP khi cài schema bằng Docker, dùng cách chạy `docker exec -i` ở mục 2. Thay tên `btl2-vscode-mysql` bằng tên container đang dùng. Nếu dán lệnh vào Terminal VS Code gặp lỗi, dán vào tab văn bản, bôi đen lệnh và gọi **Terminal: Run Selected Text In Active Terminal**. Khi mysql đang hỏi mật khẩu, đặt con trỏ ở Terminal và dùng **Ctrl+Shift+V** trên Linux. Ký tự nhập tại `Enter password:` được ẩn.
- **1142** với DML trực tiếp: xác định đang đứng ở kết nối lab. Web chỉ kết nối runtime. **Routine does not exist**: kiểm tra schema và nguồn cài/nâng cấp. Khi thấy mã lỗi của ca cố ý sai, kiểm tra SELECT sau lỗi và đọc tiếp theo kịch bản.
- **Port already in use** khi chạy Flask: dừng phiên Flask cũ do mình mở hoặc đặt `BACKEND_PORT` riêng trong `.env` rồi mở lại URL. Kiểm tra nếu chọn nhầm interpreter hoặc thiếu dependency.
- SQLTools 0.28.6 và driver 0.6.7 đã trả nhiều tab kết quả khi chạy một vùng có nhiều câu. Thử `DELIMITER` trong vùng chọn báo lỗi cú pháp. Trong phiên lab thử trên 8.4.13, các lượt Run Selected Query liên tiếp dùng cùng ID kết nối, thấy dữ liệu chưa commit của cùng phiên và rollback đưa dữ liệu về ban đầu. Khi có câu sai ở giữa, phép thử biến phiên cho thấy câu sau lỗi chưa chạy. Tách các ca cố ý sai thành lệnh riêng. Các khối ghi có `START TRANSACTION…ROLLBACK` trình diễn bằng mysql CLI trên cùng kết nối. Xem kết quả thử nghiệm theo phiên bản ở [nghiệm thu local](nghiem_thu_local.md).
- Trước lớp, mỗi thành viên tự xác nhận đủ 23 bảng, 36 CHECK, ba CALL CRUD, T1/T2, hai procedure và hai function. Mở web và SQLTools song song, tập đổi vai A/B/C, chuẩn bị PDF đúng bản, khóa dependency và image đã tải. Ghi kết quả từng máy sau khi thực hành, điền người phụ trách và tỷ lệ theo đồng thuận, rồi kiểm tra mốc in/nộp LMS của lớp.

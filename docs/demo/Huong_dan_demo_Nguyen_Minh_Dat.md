# Demo cá nhân · Nguyễn Minh Đạt (2410694)

## A. Phần được giao và các tệp liên quan

Khóa chính (PK) nhận diện một hàng. UNIQUE yêu cầu giá trị duy nhất. CHECK giới hạn các giá trị được phép ghi. CRUD gồm tạo, đọc, sửa và xóa.


BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. Mã mục theo bảng kê trong mẫu. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.a, 1.1.b, 1.1.Demo | Hiện thực 12 bảng danh tính và máy trạm, PK/UNIQUE/CHECK. Trình diễn kiểm đếm bảng và ràng buộc | [Danh tính](../../database/01_schema/01_identity.sql), [máy trạm](../../database/01_schema/02_workstations.sql), [metadata](../../database/demo/01_metadata.sql) | Sáu bảng mỗi nhóm. Toàn schema có 23 bảng, 36 CHECK. M01 vẫn hợp lệ sau ca UPDATE sai |
| 1.2.a | Hiện thực Q-P12-01 lọc máy theo khu vực | [01_operations.sql](../../database/05_queries/01_operations.sql) | M01, M02, M04 ở KV01 theo thứ tự vị trí |
| 2.1.a–c, 2.1.Demo | Hiện thực và demo ba thủ tục thêm, sửa, xóa khu vực | [Nguồn procedure](../../database/06_procedures/04_khu_vuc_crud.sql), [ca đúng](../../database/demo/04_khu_vuc.sql), [ca sai](../../database/demo/04b_khu_vuc_sai.sql) | Thêm → sửa → xóa KVSQL09. Chứng minh ba từ chối 60009, 60002, 60015 |
| Phần 3, YC 1 | Phụ trách màn hình A – Quản lý khu vực | [SQL đối chiếu](../../database/demo/09_web_doi_chieu.sql) | Thêm, sửa, xóa KVWEB09 trên web và đọc lại dữ liệu trong MySQL |

Phần thêm 2 do Nguyễn Thành Đạt (2410709) phụ trách. Phần giải thích liên quan trong hướng dẫn này dùng để ôn chéo.

**Dữ liệu và minh chứng.** Bộ cài nạp [danh mục ban đầu](../../database/04_seed/01_reference_data.sql), [kịch bản cơ sở](../../database/04_seed/02_demo_scenarios.sql), rồi [seed bổ sung Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql). Seed là dữ liệu mẫu đã chuẩn bị để các máy cho cùng kết quả. Đối chiếu với [kết quả SQL đã lưu](../../evidence/dbms/vscode_20261121/demo_cli.txt).

## B. Từ dữ liệu đến kết quả

1. **Lược đồ (§1.1, PDF).** Tìm `CREATE TABLE TAI_KHOAN` trong tệp danh tính và `CREATE TABLE MAY_TRAM` trong tệp máy trạm ở bảng trên. Với M01, `MaMay` là định danh; CHECK xét trạng thái của chính dòng. Khi UPDATE thành INVALID, MySQL kiểm điều kiện trước khi lưu. 12 bảng là phạm vi hai tệp của Minh Đạt; phép đếm metadata đọc danh mục hệ thống của cả 23 bảng.
2. **Q01 (§1.3.1, PDF).** Bắt đầu từ máy trạm. JOIN nối mỗi máy với tên khu và nhóm máy. WHERE giữ đúng KV01 và trạng thái AVAILABLE hoặc ONLINE để theo dõi trên sơ đồ. ORDER BY xếp theo vị trí. Một máy ONLINE có thể đang phục vụ khách.
3. **Ba thủ tục (§2.1, PDF).** Thủ tục là khối SQL đã đặt tên, chạy bằng CALL. INSERT nhận mã/tên/vị trí, kiểm mã và tên trước khi thêm; UPDATE tìm đúng mã rồi đổi tên/vị trí; DELETE kiểm máy và phân công trực còn trỏ đến khu. IF chọn nhánh; SIGNAL trả lỗi nghiệp vụ. So KVSQL09 vừa tạo với KV01 đang có máy.
4. **Màn hình A (§3.2.1, PDF).** Nút Tải đọc danh sách qua [JavaScript](../../apps/frontend/src/main.js) và [route GET /areas](../../apps/backend/src/routes/read_routes.py). Nút thêm/sửa/xóa gửi POST/PATCH/DELETE qua [route ghi](../../apps/backend/src/routes/write_routes.py). Route là hàm Flask nhận yêu cầu từ trình duyệt. [Service change_area](../../apps/backend/src/services/area_service.py) kiểm quyền, gọi thủ tục tương ứng, đọc kết quả CALL rồi SELECT lại KHU_VUC qua `all_rows`. JavaScript đặt danh sách trả về vào `#areas-list`.

## C. Chạy demo và đối chiếu

Mở [hướng dẫn cài đặt và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) nếu máy chưa có schema luyện tập. Khi chạy một câu, chọn đúng kết nối, bôi đen từ đầu câu đến dấu chấm phẩy rồi chọn **Run Selected Query**. Số trang ở mỗi ca là số in ở chân trang PDF.


- Cài sẵn schema, seed và routine theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Trong SQLTools, dùng **BTL2 runtime** để đọc và CALL, **BTL2 lab** cho UPDATE trực tiếp ở ca CHECK. Dùng đúng schema luyện tập và cổng MySQL của máy.
- Chạy `SELECT DATABASE(), CURRENT_USER(), @@autocommit;`. Với bài CRUD, dùng kết nối mới có `autocommit=1` để các CALL độc lập. Mở [04_khu_vuc.sql](../../database/demo/04_khu_vuc.sql), chạy SELECT đầu và xác nhận **KVSQL09 chưa có**. Kiểm tra KV01 và M01 tồn tại. Khi dưới đây nói “chạy câu”, bôi đen từ đầu câu tới dấu chấm phẩy rồi dùng **Ctrl+E, Ctrl+E**.

### Thao tác tại lớp

**1. Bảng và CHECK (PDF).** Trong [01_metadata.sql](../../database/demo/01_metadata.sql), chọn các SELECT đếm loại bảng/ràng buộc. Chỉ `BASE TABLE = 23` và `CHECK = 36` là số của cả nhóm. Chạy `SHOW CREATE TABLE MAY_TRAM`, chỉ PK `MaMay` và `ck_may_tram_0` trên `TrangThaiMay`. Mở đoạn `CREATE TABLE TAI_KHOAN` ở [01_identity.sql](../../database/01_schema/01_identity.sql) để chỉ quy tắc UNIQUE cho tên đăng nhập. Chuyển sang **lab**, mở [01b_check_sai.sql](../../database/demo/01b_check_sai.sql). Chạy SELECT đầu, rồi chỉ câu UPDATE `TrangThaiMay='INVALID'`. Lỗi MySQL **3819** cho biết CHECK bị vi phạm. Chạy lại SELECT và đối chiếu M01 vẫn `AVAILABLE`, nhóm `VIP`.

> “Khóa chính định danh bản ghi, UNIQUE chặn trùng tên đăng nhập, CHECK kiểm tra miền giá trị ngay khi ghi. Trạng thái giả bị từ chối trước khi hàng M01 thay đổi.”

**2. Q-P12-01 (PDF).** Về **runtime**. Trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql), chọn SELECT từ `MAY_TRAM` để xem seed. Sau đó chọn **chỉ SELECT đầu, Q-P12-01** trong [01_operations.sql](../../database/05_queries/01_operations.sql). Chờ lưới kết quả hiện M01, M02, M04. Giải thích M03 cũng ở KV01 nhưng đang `MAINTENANCE`; M05 `ONLINE` nhưng thuộc KV02. Hai cột hàng/cột xếp ba vị trí `(1,1), (1,2), (2,1)`.

> “JOIN lấy tên khu và tên nhóm máy. WHERE giữ máy khả dụng hoặc đang online trong KV01, còn ORDER BY xếp theo vị trí để trình bày sơ đồ.”

**3. CRUD khu vực và sơ đồ thuật toán (PDF).** Dùng **runtime** trên schema luyện tập, mở hai file `04` và `04b`. Chạy từng CALL và SELECT để dừng đúng lúc:

| Thao tác chọn trong file | Quan sát sau thao tác |
|---|---|
| SELECT đầu ở `04`, rồi CALL INSERT | Trước đó không có KVSQL09. Sau CALL, SELECT tiếp thấy `Khu thử SQLTools`, `Tầng 2` |
| Tạm dừng, chạy riêng INSERT trùng ở `04b` | **60009** `IDEMPOTENCY_CONFLICT`. SELECT cuối `04b`: KVSQL09 giữ tên/vị trí, KV01 còn nguyên |
| CALL UPDATE ở `04` | SELECT tiếp thấy `Khu thử đã sửa`, `Tầng 3` |
| Chạy riêng UPDATE `KV_NONE` ở `04b` | **60002** `NOT_FOUND`. Chạy lại SELECT cuối để thấy KVSQL09 và KV01 giữ nguyên. Có thể chọn thêm `SELECT MaKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV_NONE';` để thấy không có hàng |
| Chạy riêng DELETE `KV01` ở `04b` | **60015** `DEPENDENCY_CONFLICT`. SELECT cuối vẫn thấy KV01. `SELECT MaMay FROM MAY_TRAM WHERE MaKhuVuc='KV01';` cho thấy còn máy phụ thuộc |
| CALL DELETE `KVSQL09` ở `04` | SELECT cuối trả `ConLai = 0` |

Mở lưu đồ xóa ở phần 2.1 của PDF cùng đoạn `sp_khu_vuc_delete` trong nguồn. Chỉ nhánh kiểm tra máy hoặc phân công trực trước khi DELETE.

> “Trên lưu đồ, nếu còn máy hoặc phân công trực, thủ tục đi vào nhánh SIGNAL. KV01 minh họa nhánh từ chối. KVSQL09 do em vừa tạo chưa có bản ghi phụ thuộc nên xóa được.”

Nếu dừng giữa CRUD, SELECT xem KVSQL09 có phải bản ghi của lượt tập này không. Khi đúng là bản ghi của mình và chưa có phụ thuộc, dọn bằng CALL DELETE trong `04` rồi kiểm tra `ConLai=0`. Ca CHECK bị từ chối không để lại thay đổi. Trước khi bàn giao, giữ nguyên KV01/M01 và xác nhận mã KVSQL09 đã được dọn.

**Mở web cho ca này.** Trong VS Code mở bản luyện tập, kiểm tra `.env` ở thư mục gốc: `DB_HOST` và `DB_PORT` trùng SQLTools, `DB_NAME=quan_net_btl2_vscode`, `DB_USER=quan_net_vscode_app`, `DB_PASSWORD` là mật khẩu **runtime**. Chọn **Run and Debug → BTL2: Chạy web (schema đã cài) → F5**. Nếu vừa đổi .env, dừng rồi chạy lại. Mở địa chỉ Flask in trong terminal (mặc định `http://127.0.0.1:5000`), đăng nhập web bằng `admin` / `MatKhau123!`. Trong SQLTools runtime, chạy `SELECT DATABASE(), CURRENT_USER();` và so với cấu hình vừa mở. Dùng mã hoặc kỳ báo cáo bên dưới để đối chiếu cả kết quả web và SQL. [Cài Python và chuẩn bị .env lần đầu](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc).

**4. Màn hình A – Quản lý khu vực (PDF).** Trong SQLTools **runtime**, mở [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql), chạy SELECT ở khối A. Bắt đầu với KVWEB09 chưa có. Trong web bấm **Tải danh sách**, sau đó:

1. Nhập mã KVWEB09, tên “Khu web 09”, vị trí “Tầng 2”. Bấm **Thêm khu vực**, chạy lại SELECT khối A và chỉ vào hàng mới.
2. Bấm mã **KVWEB09** trong danh sách để điền biểu mẫu, đổi vị trí thành “Tầng 3”, bấm **Cập nhật**. Đọc lại trên SQLTools để thấy cùng một hàng đã đổi vị trí.
3. Bấm mã **KV01** rồi bấm **Xóa**. Web báo còn phụ thuộc. Bấm **Tải danh sách** rồi chạy `SELECT MaKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV01';` để thấy khu vẫn còn.
4. Bấm mã **KVWEB09** trong danh sách, bấm **Xóa**. Chạy SELECT khối A, cần thấy 0 hàng để người sau dùng lại mã. Mở [change_area](../../apps/backend/src/services/area_service.py) nếu cần chỉ chỗ gọi thủ tục và đọc lại danh sách.

### 5. Demo bổ sung trên web · Khách vãng lai và hội viên

Hai ca dùng cùng web và schema MySQL luyện tập. Có thể trình bày nối tiếp hoặc trình bày riêng.

| Ca | Ai thao tác | Nội dung cần chứng minh |
|---|---|---|
| Khách vãng lai | Thu ngân dùng tài khoản web mẫu `cashier1` | Mở phiên khi bỏ trống mã hội viên. Phiên có tiền nạp trước, có biên lai khi đóng và máy trở lại trạng thái sẵn sàng. |
| Hội viên mới | Người chuẩn bị tạo dữ liệu bằng MySQL. Thu ngân dùng `cashier1`. Người chơi dùng tài khoản web vừa tạo. | Hội viên đăng nhập, xem phiên và ví, đặt món trong phiên và trả bằng ví. Thu ngân mở và kết thúc phiên. |

#### Chuẩn bị

1. Khởi động container MySQL luyện tập, rồi mở Flask theo cấu hình đang dùng. Đăng nhập tài khoản mẫu `cashier1` với mật khẩu web mẫu `MatKhau123!` nếu đang dùng seed mặc định.
2. Trong VS Code, kết nối SQLTools bằng `quan_net_vscode_app` vào cùng schema với Flask. Mở [file đối chiếu](../../database/demo/10b_web_phien_va_hoi_vien.sql), bôi đen khối 1 và chọn **Run Selected Query**. Với cấu hình chuẩn, cột `TenDatabase` hiển thị `quan_net_btl2_vscode`.
3. Để sẵn một máy có trạng thái `AVAILABLE`. Dùng cửa sổ thường và cửa sổ ẩn danh để giữ hai phiên đăng nhập thu ngân và hội viên cùng lúc.

#### 5.1. Khách vãng lai trả trước

1. Trong web bằng `cashier1`, vào **Phiên chơi**. Chọn một máy `AVAILABLE`. **Xóa giá trị có sẵn `TK02` trong ô Mã hội viên**, chọn **Trả trước**, nhập **`30000`** vào ô **Tiền vãng lai nạp trước**, rồi bấm **Mở phiên**.
2. Sao chép mã phiên vừa hiện trên web. Dán vào `WHERE` của khối 3 trong SQLTools và chạy khối này. Cần thấy `MaNguoiChoi = NULL`, `TienNapTruoc = 30000`, phiên `DangHoatDong`, máy `ONLINE`. Biên lai chưa được tạo nên cột `MaBienLai` còn `NULL`.
3. Ngay trong **Kết thúc phiên**, kiểm tra đúng mã phiên, chọn **Tiền mặt**, để **Tiền nhận = 0** rồi bấm **Kết thúc phiên**. Backend dùng 30.000 đồng đã nhận lúc mở phiên.
4. Chạy lại khối 3. Cần thấy `DaKetThuc`, máy `AVAILABLE`, biên lai `DaThanhToan`, `TienNhan = 30000`. `TienHoan = 30000 − TongTienGio`. Tiền giờ thay đổi theo thời gian thực tế giữa hai thao tác.

**Ý nghĩa khi trình bày.** `MaNguoiChoi = NULL` biểu diễn một phiên vãng lai. Khoản 30.000 đồng thuộc phiên. Một câu truy vấn đọc được trạng thái phiên, trạng thái máy và biên lai.

#### 5.2. Tạo và sử dụng hội viên mới

##### Tạo tài khoản mẫu một lần

Web hiện chưa có màn hình đăng ký hội viên. Phần chuẩn bị tạo tài khoản mẫu trong MySQL để sau đó đăng nhập trên web. Dùng [tệp SQL chuẩn bị hội viên](../../database/demo/10a_tao_hoi_vien_demo.sql) để tạo hồ sơ mẫu. Tệp thêm một tài khoản nhóm `HoiVien`, trạng thái `HoatDong` vào `TAI_KHOAN`, rồi thêm hồ sơ cùng mã vào `NGUOI_CHOI` với số dư ban đầu bằng 0. Backend nhận vai trò `NguoiChoi` từ hồ sơ trong `NGUOI_CHOI`.

Mở Terminal trong VS Code tại thư mục gốc của dự án rồi chạy lệnh sau. Dùng địa chỉ, cổng và tên schema theo cấu hình MySQL của Flask.

```bash
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u root -p \
  --default-character-set=utf8mb4 --database=quan_net_btl2_vscode \
  < database/demo/10a_tao_hoi_vien_demo.sql
```

Tại lời nhắc mật khẩu, nhập mật khẩu của tài khoản MySQL quản trị. Hai tài khoản MySQL runtime và lab trong bộ cài chuẩn thiếu quyền ghi vào hai bảng hồ sơ. Giữ nguyên chế độ batch mặc định để MySQL dừng nếu gặp lỗi trong giao dịch.

Trong SQLTools runtime, chạy khối 2. Cần thấy mã `TKHVDEMO09`, tên đăng nhập `hoivien_demo09`, nhóm `HoiVien`, trạng thái `HoatDong` và số dư 0. Tài khoản và số CCCD trong file là dữ liệu giả dùng cho môi trường luyện tập. Nếu thấy lỗi trùng mã khi chạy lần hai, chạy khối 2 để xác nhận tài khoản mẫu đã có. Muốn thử từ số dư 0 lần nữa, dùng một schema luyện tập sạch.

##### Kiểm tra đăng nhập, phiên và ví

1. Trong cửa sổ thứ hai, đăng nhập web bằng **`hoivien_demo09` / `HoiVienDemo09!`**. Mở **Phiên và ví của tôi**. Ví ban đầu bằng 0 và chưa có phiên đang hoạt động. Hội viên có thể xem phiên và ví, đặt dịch vụ và đọc đơn của mình.
2. Trong cửa sổ thu ngân, vào **Nạp ví**, nhập mã **`TKHVDEMO09`**, số tiền **`100000`**, chọn **Tiền mặt**, rồi bấm **Nạp ví**. Dùng khối 2 và 4 trong SQLTools để kiểm tra số dư và dòng `NapTien`. Trên cửa sổ hội viên, bấm **Làm mới** để thấy số dư mới.
3. Thu ngân vào **Phiên chơi**, chọn máy trống, nhập mã **`TKHVDEMO09`**, chọn **Trả trước**, để **Tiền vãng lai nạp trước = 0**. Nếu vừa chạy ca khách vãng lai trong cùng cửa sổ, bấm **Yêu cầu mới** trước khi **Mở phiên**. Hội viên bấm **Làm mới** để thấy phiên của mình. Dán mã phiên này vào khối 3 để kiểm tra `MaNguoiChoi = TKHVDEMO09`.
4. Hội viên vào **Đặt dịch vụ**. Chọn **Tại máy**, kiểm tra mã phiên đã được điền, chọn **Mì trứng (DV01)**, số lượng **1**, rồi bấm **Tạo đơn**. Ghi lại mã đơn. Thu ngân mở **Chi tiết đơn dịch vụ**, nhập mã, bấm **Đọc đơn** rồi **Tiếp nhận đơn**.
5. Hội viên dùng **Chi tiết đơn dịch vụ**, nhập lại mã đơn, bấm **Đọc đơn**, chọn **Trừ ví**, rồi bấm **Thanh toán đơn**. Chạy khối 2 và 4. Với giá seed 15.000 đồng, số dư ví từ **100.000 xuống 85.000 đồng**, có dòng `TruTienDichVu` gắn với mã đơn. Số **Có thể chi** trên web có thể thấp hơn số dư vì hệ thống giữ chỗ tiền giờ của phiên đang chạy.
6. Thu ngân quay lại **Phiên chơi → Kết thúc phiên**, nhập mã phiên hội viên, chọn **Trừ ví**, để **Tiền nhận = 0** rồi bấm **Kết thúc phiên**. Chạy lại khối 3 để đọc biên lai tiền máy và kiểm tra máy về `AVAILABLE`. Nếu tiền giờ lớn hơn 0, khối 4 có thêm dòng `TruTienMay` và số dư giảm thêm đúng số tiền giờ. Trên cửa sổ hội viên, bấm **Làm mới** để xác nhận đã hết phiên đang hoạt động.

**Ý nghĩa khi trình bày.** Mã `TKHVDEMO09` liên kết thông tin đăng nhập, hồ sơ và ví với phiên. Thu ngân điều khiển vòng đời phiên. Hội viên dùng tài khoản của mình để xem số dư, đặt món và thanh toán bằng ví. Hai ca tạo giao dịch thật trong schema luyện tập, nên dùng mã phiên và mã đơn vừa nhận để đối chiếu.

## D. Kịch bản nói và vấn đáp

- **6–7 phút:** 1 phút chỉ metadata/ca CHECK, 1 phút Q01, 3–4 phút CRUD và ca lỗi, 1 phút giải thích nhánh lưu đồ và dọn KVSQL09.
- **3 phút:** Đọc kết quả Q01, thêm/sửa KVSQL09, thử xóa KV01, xóa KVSQL09 và chỉ vào nhánh bị chặn. Giữ tab metadata để mở khi được hỏi.

| Câu hỏi | Trả lời |
|---|---|
| 12 bảng của bạn khác số 23 như thế nào? | Hai tệp danh tính và máy trạm có 6 + 6 bảng. 11 bảng còn lại thuộc nhóm dịch vụ, kho, ca và ví. |
| CHECK khác FK thế nào? | CHECK chặn `INVALID` trên chính dòng máy. FK yêu cầu `MaNhomMay` trỏ đến một nhóm có thật, phần Hữu Tây minh họa. |
| Vì sao M05 không xuất hiện? | `ONLINE` thỏa điều kiện trạng thái, nhưng máy thuộc KV02. Hai điều kiện phải đồng thời đúng. |
| Vì sao kiểm tra phụ thuộc dù có FK? | Procedure trả thông báo nghiệp vụ cụ thể trước khi xóa. FK vẫn bảo vệ dữ liệu nếu thao tác đi đường khác. |
| Hỏi chéo với Trần Tiến Thành: xóa KV01 ảnh hưởng Q04 ra sao? | KV01 đang được tham chiếu trong phân công trực. Giữ các hàng phân công cũng giữ dữ liệu Q04 dùng để tính giờ, trong đó TK03 trực CA01 ở hai khu nhưng chỉ tính một ca. |

Minh chứng đã lưu: [lỗi SQLTools](../../evidence/dbms/vscode_20261121/sqltools_errors.txt) · [kết quả CLI](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [test CRUD, Q01](../../tests/sql/test_p12_database.py).

## Hình và trang PDF đã đối chiếu

Số trang in ở chân trang của PDF build ngày 29/11.

| Nội dung | Hình | Trang |
|---|---|---|
| Q01, máy tại KV01 | 1.15 | 22 |
| Thủ tục thêm khu vực | 2.2 | 33 |
| Thủ tục cập nhật khu vực | 2.4 | 36 |
| Thủ tục xóa khu vực | 2.6 | 38 |
| Màn hình A | 3.3 | 59 |

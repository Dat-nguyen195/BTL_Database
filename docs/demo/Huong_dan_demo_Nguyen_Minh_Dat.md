# Demo cá nhân · Nguyễn Minh Đạt (2410694)

## A. Phần được giao và các tệp liên quan

Khóa chính (PK) nhận diện một hàng. UNIQUE yêu cầu giá trị duy nhất. CHECK giới hạn các giá trị được phép ghi. CRUD gồm tạo, đọc, sửa và xóa.


BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. Mã mục theo bảng kê trong mẫu. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.a, 1.1.b, 1.1.Demo | Hiện thực 12 bảng danh tính và máy trạm; PK/UNIQUE/CHECK | [Danh tính](../../database/01_schema/01_identity.sql), [máy trạm](../../database/01_schema/02_workstations.sql) | Sáu bảng mỗi nhóm. Demo tập trung vào truy vấn và CRUD; không cần thử CHECK hiển nhiên |
| 1.2.a | Hiện thực Q-P12-01 lọc máy theo khu vực | [01_operations.sql](../../database/05_queries/01_operations.sql) | M01, M02, M04 ở KV01 theo thứ tự vị trí |
| 2.1.a–c, 2.1.Demo | Hiện thực và demo ba thủ tục thêm, sửa, xóa khu vực | [Nguồn procedure](../../database/06_procedures/04_khu_vuc_crud.sql), [ca đúng](../../database/demo/04_khu_vuc.sql), [ca sai](../../database/demo/04b_khu_vuc_sai.sql) | Mã nhập thường được chuẩn hóa thành chữ hoa; minh họa lỗi xóa khu vực còn dữ liệu phụ thuộc |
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


- Cài sẵn schema, seed và routine theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Nếu schema đã cài từ trước, chạy lại [04_khu_vuc_crud.sql](../../database/06_procedures/04_khu_vuc_crud.sql) bằng tài khoản có quyền tạo procedure để cập nhật phần chuẩn hóa mã. Dùng **BTL2 runtime** để đọc và CALL trên đúng schema.
- Chạy `SELECT DATABASE(), CURRENT_USER(), @@autocommit;`. Với bài CRUD, dùng kết nối mới có `autocommit=1` để các CALL độc lập. Mở [04_khu_vuc.sql](../../database/demo/04_khu_vuc.sql), chạy SELECT đầu và xác nhận **KVSQL09 chưa có**. Kiểm tra KV01 và M01 tồn tại. Khi dưới đây nói “chạy câu”, bôi đen từ đầu câu tới dấu chấm phẩy rồi dùng **Ctrl+E, Ctrl+E**.

### Thao tác tại lớp

**1. Truy vấn dạng bảng (PDF).** Dùng **runtime**, chạy Q-P12-01 trong [01_operations.sql](../../database/05_queries/01_operations.sql). Chờ bảng kết quả hiện M01, M02, M04; chỉ nhanh ba cột trạng thái, khu vực và vị trí. Không cần demo đếm CHECK hay cố tình ghi trạng thái `INVALID` vì đây là kiểm tra hiển nhiên.

> “JOIN ghép tên khu và nhóm máy; WHERE lọc máy đang dùng được ở KV01; ORDER BY sắp theo vị trí. Kết quả dạng bảng giúp đối chiếu nhanh với sơ đồ.”

**2. CRUD khu vực và xử lý đầu vào (PDF).** Trong [04_khu_vuc.sql](../../database/demo/04_khu_vuc.sql), chạy SELECT đầu để xác nhận `KVSQL09` chưa có, rồi chạy INSERT. Đầu vào có mã ` kvsql09 `; procedure tự `TRIM` và viết hoa, nên SELECT sau đó hiện `KVSQL09`. Chạy tiếp UPDATE rồi DELETE và SELECT cuối để xác nhận mã đã được dọn. Chỉ chọn từng câu cần chạy, không chạy lại toàn file giữa chừng.

> “Mã khu vực được chuẩn hóa tại procedure dùng chung cho INSERT, UPDATE, DELETE; không cần tạo trigger chỉ để định dạng. Đây là xử lý dữ liệu đầu vào có tác dụng thực tế: loại khoảng trắng và thống nhất chữ hoa.”

**3. Một ràng buộc nghiệp vụ đáng xem.** Trong [04b_khu_vuc_sai.sql](../../database/demo/04b_khu_vuc_sai.sql), chỉ chạy `CALL sp_khu_vuc_delete('KV01');`. Lỗi **60015 `DEPENDENCY_CONFLICT`** vì KV01 còn máy/phân công; chạy SELECT cuối để cho thấy dữ liệu vẫn còn. Nếu còn thời gian, mới demo thêm mã trùng **60009** hoặc mã không tồn tại **60002**.

> “Không xóa khu vực còn dữ liệu phụ thuộc. Procedure trả lỗi nghiệp vụ rõ ràng, đồng thời khóa ngoại vẫn là lớp bảo vệ cuối cùng. Vì vậy em ưu tiên minh họa quan hệ phụ thuộc này thay vì thử CHECK hiển nhiên.”

Nếu dừng giữa CRUD, chỉ xóa `KVSQL09` nếu đúng là dữ liệu của lượt demo và chưa có phụ thuộc. Giữ nguyên KV01/M01.

**Mở web cho ca này.** Trong VS Code mở bản luyện tập, kiểm tra `.env` ở thư mục gốc: `DB_HOST` và `DB_PORT` trùng SQLTools, `DB_NAME=quan_net_btl2_vscode`, `DB_USER=quan_net_vscode_app`, `DB_PASSWORD` là mật khẩu **runtime**. Chọn **Run and Debug → BTL2: Chạy web (schema đã cài) → F5**. Nếu vừa đổi .env, dừng rồi chạy lại. Mở địa chỉ Flask in trong terminal (mặc định `http://127.0.0.1:5000`), đăng nhập web bằng `admin` / `MatKhau123!`. Trong SQLTools runtime, chạy `SELECT DATABASE(), CURRENT_USER();` và so với cấu hình vừa mở. Dùng mã hoặc kỳ báo cáo bên dưới để đối chiếu cả kết quả web và SQL. [Cài Python và chuẩn bị .env lần đầu](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc).

**4. Màn hình A – Quản lý khu vực (nếu cần demo web).** Trong SQLTools **runtime**, mở [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql), chạy SELECT khối A. Trong web bấm **Tải danh sách**, thêm mã `kvweb09`, rồi đối chiếu SELECT để thấy procedure lưu thành `KVWEB09`. Sau đó sửa vị trí, tải lại danh sách và đối chiếu bảng SQL; cuối cùng thử xóa KV01 để thấy thông báo còn phụ thuộc. Có thể bỏ ca xóa KVWEB09 nếu cần tiết kiệm thời gian.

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

1. Với `cashier1`, vào **Phiên chơi**, chọn máy AVAILABLE, chọn **Khách vãng lai → Trả trước** và nhập 30.000 đồng. Bấm **Mở phiên**. Mở khối 3 của tệp SQL đối chiếu, thay mã phiên bằng mã vừa nhận. Cần thấy `MaNguoiChoi = NULL`, `TienNapTruoc = 30000`, máy ONLINE.
2. Vào **Đặt dịch vụ → Tại máy**, chọn máy có phiên vãng lai. So tên máy và mã phiên trong dòng xác nhận. Chọn DV01 × 1 rồi bấm **Tạo đơn**. Chi tiết mở với tổng 15.000 đồng. Bấm **Tiếp nhận đơn** và **Thanh toán đơn** bằng tiền mặt hoặc chuyển khoản. Chạy khối 5 với mã đơn mới. Đơn chứa đúng phiên, số tiền món 15.000 đồng và không có giao dịch trừ ví.
3. Vào **Phiên chơi → Kết thúc phiên**, dùng mã đã mở, chọn **Tiền mặt** và **Tiền nhận = 0**. Chạy lại khối 3. Biên lai có `TienNhan = 30000`, `TienHoan = 30000 - TongTienGio`; máy về AVAILABLE. Tiền giờ phụ thuộc thời gian dùng thực tế. Tiền món được ghi trên đơn đã thanh toán.

#### 5.2. Tạo và sử dụng hội viên mới

1. Với `cashier1` hoặc `admin`, vào **Hội viên → Tạo hội viên**. Nhập họ, tên đệm, tên, CCCD giả duy nhất, tên đăng nhập mới và mật khẩu ban đầu. Bấm **Tạo hội viên**. Dùng mã trả về trong khối 2. Cần thấy nhóm HoiVien, trạng thái HoatDong và ví 0 đồng. Nếu nhập trùng, thông báo chỉ rõ tên đăng nhập hoặc CCCD. Routine ghi hai bảng trong một giao dịch.
2. Mở cửa sổ trình duyệt riêng, đăng nhập hội viên vừa tạo. **Phiên và ví của tôi** hiển thị ví 0 đồng và hướng dẫn liên hệ thu ngân. Trong cửa sổ thu ngân, vào **Nạp ví**, tìm và chọn theo mã, nhập 100.000 đồng, chọn tiền mặt rồi bấm **Nạp ví**. Dùng khối 2 và 4 để thấy ví 100.000 đồng, một dòng NapTien.
3. Vào **Phiên chơi → Hội viên**, tìm bằng tên đăng nhập, chọn đúng tên và mã, máy AVAILABLE và **Trả trước**. Bấm **Mở phiên**. Hội viên bấm **Làm mới**, kiểm tra máy và mã phiên. Khối 3 phải trỏ đúng mã hội viên vừa tạo.
4. Hội viên bấm **Đặt món tại máy**, thêm DV01 × 1 và DV02 × 2 bằng nút **Thêm vào đơn**. Tổng tạm tính 39.000 đồng. Bấm **Tạo đơn**, so tổng và hai dòng bằng khối 5 cùng [SQL chi tiết đơn](../../database/demo/09b_web_chi_tiet_don.sql). Thu ngân dùng mã đơn đó trong **Chi tiết đơn dịch vụ → Đọc đơn → Tiếp nhận đơn**.
5. Trên **Đơn của tôi**, chọn đơn, bấm **Làm mới đơn** nếu cần rồi **Thanh toán bằng ví**. Khối 2 và 4 cần thấy ví **61.000 đồng** trước khi thu giờ và đúng một dòng TruTienDichVu 39.000 đồng. Số **Có thể chi** đã trừ phần giữ chỗ tiền giờ.
6. Thu ngân kết thúc phiên bằng **Trừ ví**, tiền nhận 0. Khối 3 và 4 cho biết biên lai, khoản trừ giờ nếu có và trạng thái AVAILABLE. Hội viên bấm **Làm mới** để thấy ví và phiên hiện tại.

## D. Kịch bản nói và vấn đáp

- **6–7 phút:** 1 phút Q01 và bảng kết quả, 3–4 phút CRUD cùng chuẩn hóa đầu vào, 1 phút thử xóa KV01 và giải thích quan hệ phụ thuộc.
- **3 phút:** Chạy Q01, thêm/sửa/xóa `kvsql09` để thấy dữ liệu lưu thành `KVSQL09`, thử xóa KV01 và đọc thông báo phụ thuộc.

| Câu hỏi | Trả lời |
|---|---|
| 12 bảng của bạn khác số 23 như thế nào? | Hai tệp danh tính và máy trạm có 6 + 6 bảng. 11 bảng còn lại thuộc nhóm dịch vụ, kho, ca và ví. |
| CHECK khác FK thế nào? | CHECK chặn `INVALID` trên chính dòng máy. FK yêu cầu `MaNhomMay` trỏ đến một nhóm có thật, phần Hữu Tây minh họa. |
| Vì sao M05 không xuất hiện? | `ONLINE` thỏa điều kiện trạng thái, nhưng máy thuộc KV02. Hai điều kiện phải đồng thời đúng. |
| Vì sao kiểm tra phụ thuộc dù có FK? | Procedure trả thông báo nghiệp vụ cụ thể trước khi xóa. FK vẫn bảo vệ dữ liệu nếu thao tác đi đường khác. |
| Vì sao không dùng trigger để định dạng mã khu vực? | Procedure là điểm ghi dùng chung, chuẩn hóa và kiểm tra đầu vào tường minh; trigger không cần thiết cho riêng việc viết hoa. |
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
| Màn hình A | 3.3 | 60 |

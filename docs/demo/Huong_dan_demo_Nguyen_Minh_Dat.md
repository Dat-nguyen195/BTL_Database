# Demo cá nhân · Nguyễn Minh Đạt (2410694)

BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. Mã mục theo bảng kê trong mẫu. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.a, 1.1.b, 1.1.Demo | Hiện thực 12 bảng danh tính và máy trạm, PK/UNIQUE/CHECK. Trình diễn kiểm đếm bảng và ràng buộc | [Danh tính](../../database/01_schema/01_identity.sql), [máy trạm](../../database/01_schema/02_workstations.sql), [metadata](../../database/demo/01_metadata.sql) | Sáu bảng mỗi nhóm. Toàn schema có 23 bảng, 36 CHECK. M01 vẫn hợp lệ sau ca UPDATE sai |
| 1.2.a | Hiện thực Q-P12-01 lọc máy theo khu vực | [01_operations.sql](../../database/05_queries/01_operations.sql) | M01, M02, M04 ở KV01 theo thứ tự vị trí |
| 2.1.a–c, 2.1.Demo | Hiện thực và demo ba thủ tục thêm, sửa, xóa khu vực | [Nguồn procedure](../../database/06_procedures/04_khu_vuc_crud.sql), [ca đúng](../../database/demo/04_khu_vuc.sql), [ca sai](../../database/demo/04b_khu_vuc_sai.sql) | Thêm → sửa → xóa KVSQL09. Chứng minh ba từ chối 60009, 60002, 60015 |
| Thêm 2 | Thiết kế sơ đồ thuật toán của các routine bằng TikZ | [Thêm](../report/latex/diagrams/crud_insert.tex), [sửa](../report/latex/diagrams/crud_update.tex), [xóa](../report/latex/diagrams/crud_delete.tex) | Giải thích nhánh kiểm tra → ghi hoặc SIGNAL trên hình và chỉ đúng nhánh trong SQL |

Màn hình A là phần ôn liên hệ với các thủ tục trên. Bảng phân công chưa ghi người phụ trách A, B hay C.

## Trước buổi học

- Cài sẵn schema, seed và routine theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Trong SQLTools, dùng **BTL2 runtime** để đọc và CALL, **BTL2 lab** cho UPDATE trực tiếp ở ca CHECK. Dùng đúng schema luyện tập và cổng MySQL của máy.
- Chạy `SELECT DATABASE(), CURRENT_USER(), @@autocommit;`. Với bài CRUD, dùng kết nối mới có `autocommit=1` để các CALL độc lập. Mở [04_khu_vuc.sql](../../database/demo/04_khu_vuc.sql), chạy SELECT đầu và xác nhận **KVSQL09 chưa có**. Kiểm tra KV01 và M01 tồn tại. Khi dưới đây nói “chạy câu”, bôi đen từ đầu câu tới dấu chấm phẩy rồi dùng **Ctrl+E, Ctrl+E**.

## Tại lớp

**1. Bảng và CHECK.** Trong [01_metadata.sql](../../database/demo/01_metadata.sql), chọn các SELECT đếm loại bảng/ràng buộc. Chỉ `BASE TABLE = 23` và `CHECK = 36` là số của cả nhóm. Chạy `SHOW CREATE TABLE MAY_TRAM`, chỉ PK `MaMay` và `ck_may_tram_0` trên `TrangThaiMay`. Mở đoạn `CREATE TABLE TAI_KHOAN` ở [01_identity.sql](../../database/01_schema/01_identity.sql) để chỉ quy tắc UNIQUE cho tên đăng nhập. Chuyển sang **lab**, mở [01b_check_sai.sql](../../database/demo/01b_check_sai.sql). Chạy SELECT đầu, rồi chỉ câu UPDATE `TrangThaiMay='INVALID'`. Lỗi MySQL **3819** cho biết CHECK bị vi phạm. Chạy lại SELECT và đối chiếu M01 vẫn `AVAILABLE`, nhóm `VIP`.

> “Khóa chính định danh bản ghi, UNIQUE chặn trùng tên đăng nhập, CHECK kiểm tra miền giá trị ngay khi ghi. Trạng thái giả bị từ chối trước khi hàng M01 thay đổi.”

**2. Q-P12-01.** Về **runtime**. Trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql), chọn SELECT từ `MAY_TRAM` để xem seed. Sau đó chọn **chỉ SELECT đầu, Q-P12-01** trong [01_operations.sql](../../database/05_queries/01_operations.sql). Chờ lưới kết quả hiện M01, M02, M04. Giải thích M03 cũng ở KV01 nhưng đang `MAINTENANCE`; M05 `ONLINE` nhưng thuộc KV02. Hai cột hàng/cột xếp ba vị trí `(1,1), (1,2), (2,1)`.

> “JOIN lấy tên khu và tên nhóm máy. WHERE giữ máy khả dụng hoặc đang online trong KV01, còn ORDER BY xếp theo vị trí để trình bày sơ đồ.”

**3. CRUD khu vực và sơ đồ thuật toán.** Dùng **runtime** trên schema luyện tập, mở hai file `04` và `04b`. Chạy từng CALL và SELECT để dừng đúng lúc:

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

**Ôn hỏi chéo A.** Nếu được yêu cầu minh họa, mở web cùng schema theo [hướng dẫn chung, mục 5](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc). Vào **Quản lý khu vực → Tải danh sách**. Dùng mã thử **KVWEB09** trong [file đối chiếu web](../../database/demo/09_web_doi_chieu.sql), bấm **Thêm khu vực → Cập nhật → Xóa** và chạy SELECT sau mỗi nút. [area_service.py](../../apps/backend/src/services/area_service.py) cho thấy web gọi procedure. Kết thúc với KVWEB09 đã xóa. Ca web và SQL trực tiếp dùng hai mã khác nhau.

## Kịch bản và vấn đáp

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

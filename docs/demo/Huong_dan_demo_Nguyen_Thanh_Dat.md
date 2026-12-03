# Hướng dẫn demo cá nhân · Nguyễn Thành Đạt (2410709)

## A. Phần được giao và các tệp liên quan

Đầu đơn lưu thông tin chung và tổng tiền; chi tiết lưu từng món. Trigger là đoạn SQL tự chạy khi bảng thay đổi. Hàm trả về một giá trị. Giao dịch là nhóm thao tác có thể cùng lưu hoặc cùng hoàn tác (rollback).

**BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · 20% đóng góp**

Phần của Đạt trả lời một câu hỏi xuyên suốt: **Khi thu ngân sửa món, điều gì bảo đảm số tiền trên đầu đơn luôn khớp với các dòng chi tiết?** Hãy cho người xem thấy số tiền thay đổi trên MySQL, thử một thao tác bị chặn, rồi dùng hàm để tính lại tổng từ dữ liệu gốc.

Đối chiếu theo MSSV trong [bảng phân công](../report/latex/team_assignments.json) và [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 2.2.b và Demo | Hiện thực và demo T2 cập nhật tổng tiền đầu đơn | [AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql), [ca đúng](../../database/demo/06_trigger_t2.sql), [ca sai](../../database/demo/06b_trigger_t2_sai.sql) | Tổng 0 → 30.000 → 45.000 → 0, rollback xóa đơn thử. Đơn đã tiếp nhận báo 60011 |
| 2.4.b và Demo | Hiện thực và demo hàm tính tổng đơn | [Nguồn hàm](../../database/07_functions/02_functions_p12.sql), [08_ham.sql](../../database/demo/08_ham.sql) | 52.000 cho đơn có thật, NULL cho mã không tồn tại |
| Phần 3, YC 2 | Phụ trách màn hình B – Chi tiết đơn dịch vụ | [SQL đối chiếu](../../database/demo/09_web_doi_chieu.sql) | Tổng 15.000 → 39.000 → 27.000 → 15.000 trên web và MySQL |
| Thêm 1 | Kiểm thử giao dịch trên MySQL | [Ca ví](../../tests/integration/test_boundary_regressions.py) | Ví 100.000 giữ 90.000, trả đơn 15.000 nhận 409, số dư giữ nguyên |
| Thêm 2 | Lưu đồ TikZ của Phần 2 | [Nguồn hình](../report/latex/diagrams/) | Chỉ nhánh hợp lệ và nhánh 60001 trong lưu đồ doanh thu |
| Thêm 3 | Bộ đo chỉ mục có thể chạy lại | [Script](../../scripts/benchmark_five_indexes.py) · [Kết quả](../../evidence/queries/five_index_benchmark_20261129.json) | 30.000 hàng mỗi bảng, 10 lượt mỗi pha; năm cặp khớp hash |
| Thêm 4 | Tailscale Serve và MySQL dùng chung | [Tailscale Serve](Tailscale.md) · [Ảnh và kết quả cùng mã đơn](../../evidence/final_verification/tailscale_20261203/order-O20536C921BD604D5CDF/) | Hai giao diện cùng mã, tổng 30.000 đồng, hàng chờ thấy trong 1,877 giây |

**Dữ liệu và minh chứng.** Bộ cài nạp [danh mục ban đầu](../../database/04_seed/01_reference_data.sql), [kịch bản cơ sở](../../database/04_seed/02_demo_scenarios.sql), rồi [seed bổ sung Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql). Seed là dữ liệu mẫu đã chuẩn bị để các máy cho cùng kết quả. Đối chiếu với [kết quả SQL đã lưu](../../evidence/dbms/vscode_20261121/demo_cli.txt).

## B. Từ dữ liệu đến kết quả

1. **T2 (§2.2.2, PDF).** Từ [bảng chi tiết và đầu đơn](../../database/01_schema/03_services.sql), lần theo [ba trigger AFTER](../../database/08_triggers/03_order_detail_triggers.sql). INSERT lấy số lượng × giá của dòng mới (NEW); UPDATE lấy giá trị mới trừ giá trị cũ (OLD); DELETE trừ giá trị cũ. Mỗi UPDATE đầu đơn lọc đúng MaDonHang. Các trigger BEFORE ở [01_history.sql](../../database/08_triggers/01_history.sql) kiểm trạng thái trước khi thay đổi dòng. Nếu BEFORE phát lỗi, AFTER không chạy.
2. **Hàm tổng đơn (§2.4.2, PDF).** Mở [02_functions_p12.sql](../../database/07_functions/02_functions_p12.sql) ở **dòng 65**, tham số pMaDonHang là mã đầu vào. Dòng 70–73 đặt cờ và tổng ban đầu bằng 0. Dòng 76–81 khai báo cursor (bộ đọc từng dòng) chỉ lấy số lượng và đơn giá đã bán của đúng mã; handler đặt vDone=1 khi hết dữ liệu. Dòng 84–86 trả NULL nếu thiếu đầu đơn. Dòng 89–100 mở cursor, FETCH lấy từng cặp; kiểm cờ trước khi cộng để tránh cộng lại dòng cuối. IF nhận số lượng dương, giá không âm. Với ba dòng mẫu tổng là 15.000 + 12.000 + 25.000. Dòng 102–104 đóng cursor và trả 52.000; đơn có thật nhưng chưa có món trả 0. Hàm chi ví ở đầu tệp thuộc Hữu Tây.
3. **Màn hình B (§3.2.2, PDF).** [JavaScript editLine](../../apps/frontend/src/main.js) đọc mã đơn, dịch vụ và số lượng từ form. Thêm/sửa/xóa gửi POST/PATCH/DELETE tới [route edit_order_line](../../apps/backend/src/routes/write_routes.py). [Service edit_line](../../apps/backend/src/services/order_service.py) khóa đầu đơn, kiểm trạng thái rồi gọi [sp_sua_chi_tiet_don](../../database/06_procedures/06_edit_order_lines.sql). Câu ghi chi tiết kích hoạt T2. Trong cùng service, `dto` đọc lại đầu đơn và `Lines` qua [order_repo](../../apps/backend/src/repositories/order_repo.py); route trả kết quả cho JavaScript hiện ở `#line-result`.
4. **Bốn mục Phần thêm (Phần 4, PDF).** Ca kiểm thử so số dư trước/sau khi việc thanh toán bị từ chối. Lưu đồ TikZ là hình vector mô tả các nhánh xử lý. Bộ đo chỉ mục chạy cùng truy vấn trên cùng dữ liệu trước và sau tạo chỉ mục, dùng hash (giá trị kiểm tra nội dung) để so kết quả. Thêm 4 minh họa truy cập web qua Tailscale và đối chiếu cùng đơn trong MySQL. Tệp và thao tác trình bày nằm ở mục C bên dưới.

## C. Chạy demo và đối chiếu

Mở [hướng dẫn cài đặt và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) nếu máy chưa có schema luyện tập. Khi chạy một câu, chọn đúng kết nối, bôi đen từ đầu câu đến dấu chấm phẩy rồi chọn **Run Selected Query**. Số trang ở mỗi ca là số in ở chân trang PDF.


1. Cài sẵn schema, seed, routine, trigger và tài khoản theo [hướng dẫn MySQL của nhóm, mục 1–3](Huong_dan_demo_MySQL_SQLTools.md). Nếu đã có schema đúng thì chuyển thẳng sang kiểm tra. Chuẩn bị web theo mục 5 của cùng tài liệu để trình diễn màn hình B.
2. Trong SQLTools, chọn kết nối **BTL2 lab** (`quan_net_vscode_lab`) cho phần ghi trực tiếp. **BTL2 runtime** (`quan_net_vscode_app`) dùng để đọc và để web gọi thủ tục. Cả hai phải trỏ cùng host, cổng và schema. Cổng 3306 thường dùng cho MySQL cài trên Ubuntu, 13317 là ví dụ khi dùng container. Dùng cổng thực tế trong cấu hình của máy.
3. Mở sẵn bốn tab [06_trigger_t2.sql](../../database/demo/06_trigger_t2.sql), [06b_trigger_t2_sai.sql](../../database/demo/06b_trigger_t2_sai.sql), [08_ham.sql](../../database/demo/08_ham.sql), [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql). Để chạy một câu trong SQLTools, bôi đen **cả câu**, dùng **Run Selected Query** (mặc định Ctrl+E rồi Ctrl+E).
4. Chạy lần lượt các câu dưới đây. Nếu dữ liệu lệch kỳ vọng, kiểm tra lại kết nối và seed trước khi trình bày.

```sql
SELECT VERSION(), DATABASE(), CURRENT_USER(), @@port;
SELECT MaDonHang, TrangThaiPhucVu, TrangThaiThanhToan, TongTien
FROM DON_GOI_DICH_VU WHERE MaDonHang = 'DH_P12_01';
SELECT COUNT(*) AS DonThuDangTonTai
FROM DON_GOI_DICH_VU WHERE MaDonHang = 'DH_SQL_T2';
```

Kỳ vọng: đúng schema luyện tập (mặc định `quan_net_btl2_vscode`), đơn mẫu ở trạng thái `DaTiepNhan`, `DaThanhToan`, tổng **52.000 đồng**. Mã dùng cho giao dịch thử `DH_SQL_T2` có số đếm **0**. Khi chạy qua Docker, `@@port` có thể trả cổng nội bộ 3306 dù kết nối từ VS Code qua cổng host 13317.

### T2 · §2.2.2, PDF

**Mở đầu:** “Em lưu tổng tiền trong bảng đầu đơn để màn hình thu ngân đọc được ngay. Giá bán và số lượng từng món nằm ở bảng chi tiết. Em sẽ chỉ sửa bảng chi tiết rồi đọc cả hai bảng để kiểm tra MySQL đã cập nhật đầu đơn.”

**Kiểm tra trước T2.** Trên lab chạy SELECT DV01 và SELECT đơn DH_SQL_T2. Cần thấy giá 15000 và 0 dòng đơn thử. Nếu có đơn, kiểm tra bằng kết nối độc lập để phân biệt dữ liệu chưa commit trên phiên hiện tại. Rollback giao dịch thử của chính mình khi còn mở. Giữ dữ liệu chưa rõ nguồn, dùng schema luyện tập mới khi cần.

**Ca hợp lệ.** Trong **BTL2 lab**, mở [06_trigger_t2.sql](../../database/demo/06_trigger_t2.sql). Bôi đen toàn bộ từ START TRANSACTION tới hết hai SELECT sau ROLLBACK, chạy **Run Selected Query một lần**. Mở lần lượt các tab đầu đơn và chi tiết. Nếu driver không gửi được nguyên khối, chạy tệp qua mysql một phiên như mục 4 của hướng dẫn chung, nhập mật khẩu lab.

| Dừng ở kết quả | Chỉ cho giảng viên xem | Giải thích |
|---|---|---|
| Tạo đầu đơn thử | `DH_SQL_T2`, tổng 0, chưa có dòng | Trạng thái ban đầu là `MoiDat`. |
| INSERT DV01, 2 × 15.000 | Dòng có thành tiền 30.000; đầu đơn 30.000 | AFTER INSERT cộng giá trị dòng mới. |
| UPDATE số lượng từ 2 lên 3 | Dòng thành 45.000; đầu đơn 45.000 | Chênh lệch là 15.000. Cộng toàn bộ 45.000 lần nữa sẽ cho kết quả sai 75.000. |
| DELETE DV01 | Hết dòng; đầu đơn về 0 | AFTER DELETE trừ 45.000 theo giá trị cũ. |
| ROLLBACK | Hai SELECT cuối đều không còn bản ghi của mã thử | Giao dịch bao gồm cả bước tạo đầu đơn. Có thể chạy lại file. |

Trong file, chỉ vào câu UPDATE số lượng và SELECT đầu đơn sau nó. Toàn bộ giao dịch chạy trên **một kết nối** nên các SELECT thấy dữ liệu trước rollback. Tab SQLTools độc lập không thấy đơn chưa commit. Nếu dừng giữa chừng trong một phiên tương tác còn mở, chạy ROLLBACK trên đúng phiên đó. Mở [ba AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql) nếu được hỏi về công thức.

**Ca bị chặn.** Chuyển lại **BTL2 lab** trong SQLTools, mở file `06b`. Chạy hai SELECT đầu để ghi nhận đơn mẫu 52.000 và ba dòng DV01, DV02, DV03. Sau đó bôi đen và chạy **riêng từng câu** INSERT DV04, UPDATE DV01, DELETE DV01. Đặc biệt, chọn **riêng dòng 7** để thử đổi DV01 từ 1 lên 2. Sau **mỗi** lỗi, chọn hai SELECT cuối (dòng 10–11): DV01 vẫn có số lượng **1**, thành tiền **15.000**. Cả ba lần đều phải báo `IMMUTABLE_DOCUMENT` (mã MySQL **60011**); ba dòng và tổng vẫn như ban đầu. Đừng chạy cả file ca sai thành một lượt vì client có thể dừng ở lỗi đầu tiên.

**Câu giải thích cần nhớ:** “Các BEFORE trigger kiểm tra trạng thái phục vụ. Đơn mẫu đã tiếp nhận nên MySQL từ chối ngay cả khi ghi trực tiếp bằng tài khoản lab. Các AFTER trigger duy trì tổng khi thao tác hợp lệ. Ở luồng web, service và thủ tục còn kiểm tra cả trạng thái thanh toán.” Có thể mở [nguồn trigger bảo vệ](../../database/08_triggers/01_history.sql) và [thủ tục sửa chi tiết](../../database/06_procedures/06_edit_order_lines.sql) để đối chiếu vị trí kiểm tra.

### Hàm fn_tong_tien_don · §2.4.2, PDF

Trong SQLTools, dùng kết nối runtime hoặc lab. Mở `08_ham.sql`, chạy **hai câu SELECT cuối**. Câu thứ nhất hiển thị chi tiết đơn mẫu. Hãy chỉ vào **đơn giá bán đã lưu trên dòng** và tự cộng trước khi chạy câu gọi hàm.

| Dòng | Số lượng × đơn giá bán | Thành tiền |
|---|---:|---:|
| DV01 | 1 × 15.000 | 15.000 |
| DV02 | 1 × 12.000 | 12.000 |
| DV03 | 1 × 25.000 | 25.000 |
| **Tổng** | | **52.000** |

Câu thứ hai cho `fn_tong_tien_don('DH_P12_01') = 52000` và `fn_tong_tien_don('DH_NONE') = NULL`. Để đặt hai cách tính cạnh nhau ngay trên màn hình, chạy:

```sql
SELECT MaDonHang, TongTien AS TongLuuTrenDauDon,
       fn_tong_tien_don(MaDonHang) AS TongTinhTuChiTiet
FROM DON_GOI_DICH_VU WHERE MaDonHang = 'DH_P12_01';
```

**Xem trực tiếp trường hợp trả 0.** Trên **lab**, mở file 06 ở một tab thử. Chọn từ START TRANSACTION đến SELECT chi tiết đầu tiên (trước INSERT DV01). Sao chép vào tab SQL mới rồi nối ba câu dưới đây. Chỉ chạy khi DH_SQL_T2 chưa tồn tại. Bôi đen và chạy **cả khối một lượt**:

```sql
SELECT fn_tong_tien_don('DH_SQL_T2') AS TongDonRong;
ROLLBACK;
SELECT COUNT(*) AS ConLai FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2';
```

Khi đầu đơn còn tồn tại, tab TongDonRong trả **0**. Sau hoàn tác, tab ConLai bằng **0 hàng được đếm**. Để minh họa mã thiếu, quay lại câu gọi hàm với DH_NONE trong file 08 và đọc ô **NULL**. Dùng Hình 2.23 PDF để chỉ ba dòng của đơn có tổng 52.000.

### Màn hình B · §3.2.2, PDF

1. **Mở web cho ca này.** Trong VS Code mở bản luyện tập, kiểm tra `.env` ở thư mục gốc: `DB_HOST` và `DB_PORT` trùng SQLTools, `DB_NAME=quan_net_btl2_vscode`, `DB_USER=quan_net_vscode_app`, `DB_PASSWORD` là mật khẩu **runtime**. Chọn **Run and Debug → BTL2: Chạy web (schema đã cài) → F5**. Nếu vừa đổi .env, dừng rồi chạy lại. Mở địa chỉ Flask in trong terminal (mặc định `http://127.0.0.1:5000`), đăng nhập web bằng `admin` / `MatKhau123!`. Trong SQLTools runtime, chạy `SELECT DATABASE(), CURRENT_USER();` và so với cấu hình vừa mở. Dùng mã hoặc kỳ báo cáo bên dưới để đối chiếu cả kết quả web và SQL. [Cài Python và chuẩn bị .env lần đầu](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc).
2. Ở **Đặt dịch vụ**, chọn kênh **Tại quầy** (web tự bỏ liên kết phiên), chọn **DV01**, nhập **1** rồi bấm **Tạo đơn**. Giao diện tự mở chi tiết và điền mã đơn vừa tạo. Dùng mã hiển thị này thay cả hai chỗ `MA_DON_TU_WEB` trong hai SELECT phần B của file `09`, chạy bằng SQLTools runtime.
3. Chi tiết đơn mới đã mở. Để mở lại đơn cũ, chọn hoặc nhập mã rồi bấm **Đọc đơn**. Làm lần lượt các bước dưới. Sau mỗi thao tác, chạy hai SELECT trong file `09` để đối chiếu đầu đơn và dòng chi tiết đã ghi nhận.

| Thao tác web | Tổng phải thấy trên web và MySQL |
|---|---:|
| Đơn vừa tạo với DV01 × 1 | 15.000 |
| Chọn món DV02 có tên và giá, số lượng 2 → **Thêm dòng** | 39.000 |
| Giữ DV02, đổi số lượng 1 → **Sửa số lượng** | 27.000 |
| Chọn DV02 → **Xóa dòng** | 15.000 |
| Ngay trong **Chi tiết đơn dịch vụ → Xử lý đơn**, kiểm tra mã đã điền rồi bấm **Tiếp nhận đơn** | Nút sửa bị khóa và có lý do. API sửa trả 409 INVALID_STATE. Vẫn còn DV01, tổng 15.000 |

**Lời trình bày phần kiến trúc:** “Trình duyệt gửi POST, PATCH hoặc DELETE đến route `edit_order_line`. Service `edit_line` kiểm tra vai trò, khóa đầu đơn và kiểm tra trạng thái rồi gọi `sp_sua_chi_tiet_don`. Thao tác chi tiết kích hoạt T2 trong cùng giao dịch. Em đọc lại cả hai bảng qua SQLTools để đối chiếu.” Nếu web chặn sau khi tiếp nhận, lỗi có thể xuất phát từ service trước khi tới trigger. Ca SQL trực tiếp trong file 06 chứng minh lớp bảo vệ tại DB.

**Bàn giao chung:** xác nhận `DH_SQL_T2` đã mất sau rollback, `DH_P12_01` vẫn nguyên ba dòng và 52.000 đồng. Ca web tạo một đơn riêng; báo mã đó cho người sau và bấm **Đơn mới** trước lượt tập kế tiếp. Dùng một mã mới cho mỗi lượt, giữ nguyên hai đơn seed mà phần doanh thu sử dụng.

### Thêm 1–4 · PDF

| Khi giảng viên hỏi | Mở và chỉ ngay kết quả |
|---|---|
| Thêm 1 · Kiểm thử giao dịch | Mở [ca ví giữ tiền cho phiên đang chơi](../../tests/integration/test_boundary_regressions.py), tìm `test_old_order_must_reserve_current_session_hour_fee`. Ví 100.000 giữ 90.000, còn 10.000. Thanh toán đơn 15.000 trả HTTP 409 (xung đột trạng thái) và mã INSUFFICIENT_FUNDS. Chỉ hai phép so kết quả lỗi và số dư sau yêu cầu, rồi tìm cùng tên trong [JUnit đã lưu](../../evidence/final_verification/zip_20261128/pytest.xml). |
| Thêm 2 · Lưu đồ TikZ | Mở [revenue.tex](../report/latex/diagrams/revenue.tex) cạnh Hình 2.16 PDF. Lần theo hai nhánh với 01–31/10 và 01/10–01/11. Đối chiếu [kết quả đã chạy](../../evidence/final_verification/zip_20261128/sql.txt): 31 ngày hoặc lỗi 60001. |
| Thêm 3 · Bộ đo chỉ mục | Mở [script](../../scripts/benchmark_five_indexes.py), tìm CASES và iterations, rồi [số đo](../../evidence/queries/five_index_benchmark_20261129.json) cạnh Bảng 1.5 PDF. Dữ liệu tổng hợp 30.000 hàng mỗi bảng, 10 lượt mỗi pha. Cặp truy vấn đơn đều trả 720 dòng. So result_sha256 ở hai pha trước khi so mean_ms. |
| Thêm 4 · Tailscale | Mở mục 4.7 trong PDF và đối chiếu kết quả ca O20536C921BD604D5CDF. Player1 dùng HTTPS, cashier1 dùng web local, SQL đọc DV01 × 2 ở trạng thái MoiDat. [Tailscale Serve](Tailscale.md) · [Ảnh và kết quả cùng mã đơn](../../evidence/final_verification/tailscale_20261203/order-O20536C921BD604D5CDF/) |

- Mở [test SQL](../../tests/sql/test_p12_database.py). Tìm `test_trigger_t_p12_02_order_total_maintenance` và chỉ một dòng assert. Bộ test này thêm cả DV02 nên dãy tổng là **30.000 → 42.000 → 57.000 → 45.000**. File 06 chỉ dùng DV01. Hàm được kiểm tra trong `test_functions_p12`, còn `test_functions_p12_large_amounts` kiểm tra tổng 10 tỷ đồng.
- Mở [test tích hợp](../../tests/integration/test_order_lines_p3.py). Chỉ ra một ca như `test_edit_competes_with_accept` để giải thích tại sao cần kiểm tra khi thao tác sửa và tiếp nhận cùng tranh quyền trên một đơn. [Test trình duyệt](../../tests/e2e/test_browser_p3.py) kiểm tra thao tác qua giao diện; test SQL gọi DB trực tiếp.
- Khi cần minh chứng nhanh, mở [JUnit ngày 21/11](../../evidence/final_verification/all_20261121.xml): **113 đạt, 0 lỗi, 0 bỏ qua trong lượt đã lưu**. Nếu giảng viên yêu cầu chạy tại chỗ, chuẩn bị trước môi trường kiểm thử theo [tests/README.md](../../tests/README.md), cài dependency dev và cấu hình `TD_TEST_DB_PORT` cùng tài khoản test đủ quyền tạo schema/user **trên MySQL dành riêng cho test**. Từ gốc repo chạy:

```bash
apps/backend/.venv/bin/python -m pytest -q \
  tests/sql/test_p12_database.py::test_trigger_t_p12_02_order_total_maintenance \
  tests/sql/test_p12_database.py::test_functions_p12 \
  tests/integration/test_order_lines_p3.py::test_edit_lines_trigger_and_original_replay
```

Đọc số **passed** trên terminal. Nếu hiện **skipped**, kiểm tra biến cấu hình DB test; lượt đó chưa thực thi ca tích hợp.

## D. Kịch bản nói và vấn đáp

- **6–8 phút:** 3 phút T2 đúng/sai, 1–2 phút hàm, 2 phút mở route/service và đối chiếu test. Dành lượt cuối cho màn hình B và so lại hai bảng trong file 09.
- **3 phút:** chạy nguyên file 06, thử một UPDATE bị chặn trong 06b và đọc lại tổng, rồi chạy hai SELECT cuối của file 08. Kết bằng một câu về đường đi từ Flask tới MySQL.

| Giảng viên có thể hỏi | Trả lời bằng ví dụ vừa chạy |
|---|---|
| Vì sao cần trigger khi đã có CHECK? | Tổng đầu đơn phụ thuộc nhiều dòng ở một bảng khác. CHECK trên một dòng chi tiết có thể ràng buộc số lượng; trigger cập nhật đầu đơn sau mỗi thay đổi. |
| Vì sao UPDATE dùng cả OLD và NEW? | Đổi từ 2 lên 3 món giá 15.000 chỉ làm tổng tăng 15.000. Công thức là tổng cũ + giá trị dòng mới − giá trị dòng cũ. |
| Vì sao không lấy giá hiện tại trong bảng dịch vụ khi tính lại tiền? | Đơn giá trên dòng ghi nhận giá lúc bán. Thay đổi giá trong thực đơn về sau không nên làm đổi giá trị đơn đã ghi. |
| Vì sao SQL lab có thể xóa dòng cuối nhưng màn hình B giữ lại DV01? | File lab thử DML trực tiếp để quan sát tổng về 0. Thủ tục sửa qua web có thêm quy tắc đơn phải còn ít nhất một dòng. |
| Hỏi chéo với Nguyễn Phúc Bảo Đạt: vì sao đơn nháp đã có tổng nhưng chưa vào doanh thu ngày? | T2 tính giá trị dòng ở mọi thay đổi hợp lệ của đơn nháp. Thủ tục doanh thu lọc theo lúc thanh toán và lúc hoàn. Có tổng tiền đầu đơn chưa đồng nghĩa quán đã thu tiền. |

**Câu kết:** “Em đã cho thấy số tiền đầu đơn thay đổi đúng sau thêm, sửa, xóa; đơn đã tiếp nhận từ chối thay đổi; và hàm tính lại từ ba dòng độc lập trả đúng 52.000 đồng.”

## Hình và trang PDF đã đối chiếu

Số trang in ở chân trang của PDF build ngày 29/11.

| Nội dung | Hình | Trang |
|---|---|---|
| T2 cập nhật tổng đơn | 2.13 | 44 |
| Hàm tổng tiền đơn | 2.24 | 57 |
| Màn hình B | 3.5 | 62 |
| Đầu đơn thử tổng 0 | C.12 | 83 |
| T2 sau UPDATE, tổng 45.000 | C.14 | 84 |
| Sau rollback, đơn thử mất | C.16 | 85 |
| Chi tiết được bảo toàn sau ba lỗi | C.22 | 88 |
| SQLTools đối chiếu đúng đơn web | D.3 | 92 |


### Giỏ nhiều món và giữ ca T2

Thu ngân hoặc quản lý mở **Đặt dịch vụ → Tại quầy**, chọn DV01 × 1 và DV02 × 2, bấm **Thêm vào đơn** cho từng món. Có thể sửa lượng trong giỏ hoặc bấm **Bỏ**. Bấm **Tạo đơn**, sao mã ở **Chi tiết đơn dịch vụ**. Dùng [SQL đọc đầu và dòng](../../database/demo/09b_web_chi_tiet_don.sql) với đúng mã. Cần thấy 2 dòng, 15.000 + 24.000 = **39.000 đồng** và MaPhien NULL. Giữ nguyên giỏ và mã yêu cầu khi thử gửi lại để kiểm tra không sinh đơn thứ hai. Dùng **Đơn mới** khi chủ ý tạo giao dịch khác.

Muốn trình bày dãy T2 cũ, tạo một đơn chỉ có DV01 × 1, sau đó thêm DV02 × 2 → sửa × 1 → xóa DV02 ở **Chi tiết đơn dịch vụ**. So các tổng theo thứ tự 15.000, 39.000, 27.000, 15.000. Sau tiếp nhận, web khóa nút sửa. Ca SQL T2 bị chặn dùng [06b](../../database/demo/06b_trigger_t2_sai.sql) với đơn đã khóa, chạy từng câu.

## Demo từ laptop của Thành Đạt

[Hướng dẫn bật link HTTPS, thao tác song song và đối chiếu đúng mã đơn trong SQLTools](Laptop_server_demo.md).

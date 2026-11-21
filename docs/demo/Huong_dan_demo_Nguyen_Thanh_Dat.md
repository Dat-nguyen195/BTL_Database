# Hướng dẫn demo cá nhân · Nguyễn Thành Đạt (2410709)
**BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · 20% đóng góp**

Phần của Đạt trả lời một câu hỏi xuyên suốt: **Khi thu ngân sửa món, điều gì bảo đảm số tiền trên đầu đơn luôn khớp với các dòng chi tiết?** Hãy cho người xem thấy số tiền thay đổi trên MySQL, thử một thao tác bị chặn, rồi dùng hàm để tính lại tổng từ dữ liệu gốc.

Đối chiếu theo MSSV trong [bảng phân công](../report/latex/team_assignments.json) và [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 2.2.b và Demo | Hiện thực và demo T2 cập nhật tổng tiền đầu đơn | [AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql), [ca đúng](../../database/demo/06_trigger_t2.sql), [ca sai](../../database/demo/06b_trigger_t2_sai.sql) | Tổng 0 → 30.000 → 45.000 → 0, rollback xóa đơn thử. Đơn đã tiếp nhận báo 60011 |
| 2.4.b và Demo | Hiện thực và demo hàm tính tổng đơn | [Nguồn hàm](../../database/07_functions/02_functions_p12.sql), [08_ham.sql](../../database/demo/08_ham.sql) | 52.000 cho đơn có thật, NULL cho mã không tồn tại |
| Thêm 1 | Tích hợp backend Flask và bộ kiểm thử tự động | [Route](../../apps/backend/src/routes/write_routes.py), [service](../../apps/backend/src/services/order_service.py), [test tích hợp](../../tests/integration/test_order_lines_p3.py) | Giải thích giao dịch, khóa đầu đơn và bằng chứng test gửi lại yêu cầu |

Demo chính ở mục 2–3 là kiểm tra thủ công, chỉ dùng SQL. Màn hình B là phần ôn để liên hệ Flask với T2. Hồ sơ hiện để trống cả ba dòng A/B/C.

## 1. Chuẩn bị trước giờ báo cáo

1. Cài sẵn schema, seed, routine, trigger và tài khoản theo [hướng dẫn MySQL của nhóm, mục 1–3](Huong_dan_demo_MySQL_SQLTools.md). Nếu đã có schema đúng thì chuyển thẳng sang kiểm tra. Chuẩn bị web theo mục 5 của cùng tài liệu nếu sẽ minh họa màn hình B.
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

## 2. Trigger T2 · khoảng 3 phút

**Mở đầu:** “Em lưu tổng tiền trong bảng đầu đơn để màn hình thu ngân đọc được ngay. Giá bán và số lượng từng món nằm ở bảng chi tiết. Em sẽ chỉ sửa bảng chi tiết rồi đọc cả hai bảng để kiểm tra MySQL đã cập nhật đầu đơn.”

**Ca hợp lệ.** Trong **Terminal → New Terminal** ở gốc repo, chạy cả file bằng mysql CLI. Ví dụ dùng cổng 13317 của schema luyện tập theo hướng dẫn chung. Nếu máy dùng cổng 13307 hoặc cổng khác, sửa giá trị trong lệnh theo kết nối đã kiểm tra. Tùy chọn `--table` giúp đọc kết quả khi chiếu.

```bash
mysql --protocol=TCP -h 127.0.0.1 -P 13317 -u quan_net_vscode_lab -p \
  --database=quan_net_btl2_vscode --default-character-set=utf8mb4 \
  --batch --table < database/demo/06_trigger_t2.sql
```

| Dừng ở kết quả | Chỉ cho giảng viên xem | Giải thích |
|---|---|---|
| Tạo đầu đơn thử | `DH_SQL_T2`, tổng 0, chưa có dòng | Trạng thái ban đầu là `MoiDat`. |
| INSERT DV01, 2 × 15.000 | Dòng có thành tiền 30.000; đầu đơn 30.000 | AFTER INSERT cộng giá trị dòng mới. |
| UPDATE số lượng từ 2 lên 3 | Dòng thành 45.000; đầu đơn 45.000 | Chênh lệch là 15.000. Cộng toàn bộ 45.000 lần nữa sẽ cho kết quả sai 75.000. |
| DELETE DV01 | Hết dòng; đầu đơn về 0 | AFTER DELETE trừ 45.000 theo giá trị cũ. |
| ROLLBACK | Hai SELECT cuối đều không còn bản ghi của mã thử | Giao dịch bao gồm cả bước tạo đầu đơn. Có thể chạy lại file. |

Trong file, chỉ vào câu UPDATE số lượng và SELECT đầu đơn sau nó. Toàn bộ giao dịch chạy trên **một kết nối** nên các SELECT thấy dữ liệu trước rollback. Tab SQLTools độc lập không thấy đơn chưa commit. Nếu dừng giữa chừng trong một phiên tương tác còn mở, chạy ROLLBACK trên đúng phiên đó. Mở [ba AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql) nếu được hỏi về công thức.

**Ca bị chặn.** Chuyển lại **BTL2 lab** trong SQLTools, mở file `06b`. Chạy hai SELECT đầu để ghi nhận đơn mẫu 52.000 và ba dòng DV01, DV02, DV03. Sau đó bôi đen và chạy **riêng từng câu** INSERT DV04, UPDATE DV01, DELETE DV01. Sau **mỗi** lỗi, chạy lại hai SELECT. Cả ba lần đều phải báo `IMMUTABLE_DOCUMENT` (mã MySQL **60011**); ba dòng và tổng vẫn như ban đầu. Đừng chạy cả file ca sai thành một lượt vì client có thể dừng ở lỗi đầu tiên.

**Câu giải thích cần nhớ:** “Các BEFORE trigger kiểm tra trạng thái phục vụ. Đơn mẫu đã tiếp nhận nên MySQL từ chối ngay cả khi ghi trực tiếp bằng tài khoản lab. Các AFTER trigger duy trì tổng khi thao tác hợp lệ. Ở luồng web, service và thủ tục còn kiểm tra cả trạng thái thanh toán.” Có thể mở [nguồn trigger bảo vệ](../../database/08_triggers/01_history.sql) và [thủ tục sửa chi tiết](../../database/06_procedures/06_edit_order_lines.sql) để đối chiếu vị trí kiểm tra.

## 3. Hàm fn_tong_tien_don · khoảng 2 phút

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

**Giải thích code:** Mở [02_functions_p12.sql](../../database/07_functions/02_functions_p12.sql), tìm `CREATE FUNCTION fn_tong_tien_don` (tên trong file được bọc bằng dấu backtick). Hàm kiểm tra đầu đơn tồn tại, mở cursor, dùng FETCH để lấy từng cặp số lượng và đơn giá rồi cộng dồn. Khi đọc hết dòng, handler đặt cờ dừng; hàm đóng cursor và trả về DECIMAL(18,0). **Đơn không tồn tại trả NULL; đơn tồn tại nhưng chưa có dòng trả 0** do biến tổng khởi tạo bằng 0. Hàm chỉ đọc dữ liệu. Nếu được hỏi cách làm ngắn hơn, có thể dùng SUM trong một truy vấn, nhưng vẫn phải phân biệt hai trường hợp trên; phiên bản trong bài minh họa điều kiện và vòng lặp theo mục 2.4.

## 4. Liên hệ backend Flask và ôn màn hình B · khoảng 2–3 phút

1. Trong VS Code chọn cấu hình **BTL2: Chạy web (schema đã cài)** và bấm **F5**. Mở `http://127.0.0.1:5000` (hoặc cổng đã cấu hình). Đăng nhập tài khoản quản lý demo theo mục 5 của hướng dẫn nhóm. Web sử dụng kết nối MySQL runtime trong `.env`.
2. Ở **Đặt dịch vụ**, chọn kênh **TaiQuay**, bỏ trống mã phiên, chọn **DV01**, nhập **1** rồi bấm **Tạo đơn**. Sao chép mã đơn vừa trả về. Dùng mã mới này thay cả hai chỗ `MA_DON_TU_WEB` trong hai SELECT phần B của file `09`, chạy bằng SQLTools runtime.
3. Vào **Chi tiết đơn dịch vụ**, nhập mã rồi bấm **Đọc đơn**. Làm lần lượt các bước dưới. Sau mỗi thao tác, chạy hai SELECT trong file `09` để đối chiếu đầu đơn và dòng chi tiết đã ghi nhận.

| Thao tác web | Tổng phải thấy trên web và MySQL |
|---|---:|
| Đơn vừa tạo với DV01 × 1 | 15.000 |
| Nhập DV02, số lượng 2 → **Thêm dòng** | 39.000 |
| Giữ DV02, đổi số lượng 1 → **Sửa số lượng** | 27.000 |
| Chọn DV02 → **Xóa dòng** | 15.000 |
| **Tiếp nhận đơn** theo đúng mã trên, rồi thử thêm DV02 | Bị từ chối; vẫn còn DV01 và tổng 15.000 |

**Lời trình bày phần kiến trúc:** “Trình duyệt gửi POST, PATCH hoặc DELETE đến route `edit_order_line`. Service `edit_line` kiểm tra vai trò, khóa đầu đơn và kiểm tra trạng thái rồi gọi `sp_sua_chi_tiet_don`. Thao tác chi tiết kích hoạt T2 trong cùng giao dịch. Em đọc lại cả hai bảng qua SQLTools để đối chiếu.” Nếu web chặn sau khi tiếp nhận, lỗi có thể xuất phát từ service trước khi tới trigger. Ca SQL trực tiếp ở mục 2 chứng minh lớp bảo vệ tại DB.

**Bàn giao chung:** xác nhận `DH_SQL_T2` đã mất sau rollback, `DH_P12_01` vẫn nguyên ba dòng và 52.000 đồng. Ca web tạo một đơn riêng; báo mã đó cho người sau và bấm **Đơn mới** trước lượt tập kế tiếp. Dùng một mã mới cho mỗi lượt, giữ nguyên hai đơn seed mà phần doanh thu sử dụng.

## 5. Trình bày bằng chứng kiểm thử · khoảng 1 phút

Khi kiểm tra thủ công tại lớp, dùng bảng đối chiếu ở mục 2 và 3. Hai ca này chạy qua MySQL nên không cần Python hay pytest. Phần dưới dùng để giải thích thêm phạm vi bộ kiểm thử tự động.

- Mở [test SQL](../../tests/sql/test_p12_database.py). Tìm `test_trigger_t_p12_02_order_total_maintenance` và chỉ một dòng assert. Bộ test này thêm cả DV02 nên dãy tổng là **30.000 → 42.000 → 57.000 → 45.000**. File demo ở mục 2 chỉ dùng DV01. Hàm được kiểm tra trong `test_functions_p12`, còn `test_functions_p12_large_amounts` kiểm tra tổng 10 tỷ đồng.
- Mở [test tích hợp](../../tests/integration/test_order_lines_p3.py). Chỉ ra một ca như `test_edit_competes_with_accept` để giải thích tại sao cần kiểm tra khi thao tác sửa và tiếp nhận cùng tranh quyền trên một đơn. [Test trình duyệt](../../tests/e2e/test_browser_p3.py) kiểm tra thao tác qua giao diện; test SQL gọi DB trực tiếp.
- Khi cần minh chứng nhanh, mở [JUnit ngày 21/11](../../evidence/final_verification/all_20261121.xml): **113 đạt, 0 lỗi, 0 bỏ qua trong lượt đã lưu**. Nếu giảng viên yêu cầu chạy tại chỗ, chuẩn bị trước môi trường kiểm thử theo [tests/README.md](../../tests/README.md), cài dependency dev và cấu hình `TD_TEST_DB_PORT` cùng tài khoản test đủ quyền tạo schema/user **trên MySQL dành riêng cho test**. Từ gốc repo chạy:

```bash
apps/backend/.venv/bin/python -m pytest -q \
  tests/sql/test_p12_database.py::test_trigger_t_p12_02_order_total_maintenance \
  tests/sql/test_p12_database.py::test_functions_p12 \
  tests/integration/test_order_lines_p3.py::test_edit_lines_trigger_and_original_replay
```

Đọc số **passed** trên terminal. Nếu hiện **skipped**, kiểm tra biến cấu hình DB test; lượt đó chưa thực thi ca tích hợp.

## 6. Kịch bản và vấn đáp

- **6–8 phút:** 3 phút T2 đúng/sai, 1–2 phút hàm, 2 phút mở route/service và đối chiếu test. Chỉ mở web B nếu cần minh họa thêm.
- **3 phút:** chạy nguyên file 06, thử một UPDATE bị chặn trong 06b và đọc lại tổng, rồi chạy hai SELECT cuối của file 08. Kết bằng một câu về đường đi từ Flask tới MySQL.

| Giảng viên có thể hỏi | Trả lời bằng ví dụ vừa chạy |
|---|---|
| Vì sao cần trigger khi đã có CHECK? | Tổng đầu đơn phụ thuộc nhiều dòng ở một bảng khác. CHECK trên một dòng chi tiết có thể ràng buộc số lượng; trigger cập nhật đầu đơn sau mỗi thay đổi. |
| Vì sao UPDATE dùng cả OLD và NEW? | Đổi từ 2 lên 3 món giá 15.000 chỉ làm tổng tăng 15.000. Công thức là tổng cũ + giá trị dòng mới − giá trị dòng cũ. |
| Vì sao không lấy giá hiện tại trong bảng dịch vụ khi tính lại tiền? | Đơn giá trên dòng ghi nhận giá lúc bán. Thay đổi giá trong thực đơn về sau không nên làm đổi giá trị đơn đã ghi. |
| Vì sao SQL lab có thể xóa dòng cuối nhưng màn hình B giữ lại DV01? | File lab thử DML trực tiếp để quan sát tổng về 0. Thủ tục sửa qua web có thêm quy tắc đơn phải còn ít nhất một dòng. |
| Hỏi chéo với Nguyễn Phúc Bảo Đạt: vì sao đơn nháp đã có tổng nhưng chưa vào doanh thu ngày? | T2 tính giá trị dòng ở mọi thay đổi hợp lệ của đơn nháp. Thủ tục doanh thu lọc theo lúc thanh toán và lúc hoàn. Có tổng tiền đầu đơn chưa đồng nghĩa quán đã thu tiền. |

**Câu kết:** “Em đã cho thấy số tiền đầu đơn thay đổi đúng sau thêm, sửa, xóa; đơn đã tiếp nhận từ chối thay đổi; và hàm tính lại từ ba dòng độc lập trả đúng 52.000 đồng.”

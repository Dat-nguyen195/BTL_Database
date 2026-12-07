# Hướng dẫn demo cá nhân · Nguyễn Thành Đạt (2410709)

**Để chạy trên lớp, bắt đầu ở [mục C](#c-chạy-demo-và-đối-chiếu).** Chọn cách chụp từng hình nếu giảng viên muốn xem từng thao tác. [Ảnh và kết quả đã chạy trên SQLTools và Chrome](../../evidence/dbms/thanh_dat_20261207/README.md)

## A. Phần được giao và các tệp liên quan

Đầu đơn lưu thông tin chung và tổng tiền; chi tiết lưu từng món. Trigger là đoạn SQL tự chạy khi bảng thay đổi. Hàm trả về một giá trị. Giao dịch là nhóm thao tác có thể cùng lưu hoặc cùng hoàn tác (rollback).

**BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · 20% đóng góp**

Phần của Đạt trả lời một câu hỏi xuyên suốt: **Khi thu ngân sửa món, điều gì bảo đảm số tiền trên đầu đơn luôn khớp với các dòng chi tiết?** Hãy cho người xem thấy số tiền thay đổi trên MySQL, thử một thao tác bị chặn, rồi dùng hàm để tính lại tổng từ dữ liệu gốc.

Đối chiếu theo MSSV trong [bảng phân công](../report/latex/team_assignments.json) và [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 2.2.b và Demo | Hiện thực và demo T2 cập nhật tổng tiền đầu đơn | [AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql), [ca đúng cho SQLTools](../../database/demo/06c_t2_trinh_bay.sql), [ca sai](../../database/demo/06b_trigger_t2_sai.sql) | Tổng 0 → 30.000 → 45.000 → 0, rollback xóa đơn thử. Đơn đã tiếp nhận báo 60011 |
| 2.4.b và Demo | Hiện thực và demo hàm tính tổng đơn | [Nguồn hàm](../../database/07_functions/02_functions_p12.sql), [08_ham.sql](../../database/demo/08_ham.sql) | 52.000 cho đơn có thật, NULL cho mã không tồn tại |
| Phần 3, YC 2 | Phụ trách màn hình B – Chi tiết đơn dịch vụ | [SQL đối chiếu](../../database/demo/09b_web_chi_tiet_don.sql) | Tổng 15.000 → 39.000 → 27.000 → 15.000 trên web và MySQL |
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

Trong SQLTools chọn kết nối **BTL2 Lab - Demo** của bạn. Bôi đen từng vùng được chỉ dưới đây và chọn **Run Selected Query**. Kiểm tra kết nối bằng một câu riêng.

```sql
SELECT CURRENT_USER() AS TaiKhoan, DATABASE() AS TenDatabase;
```

Cần thấy `quan_net_vscode_lab@%` và `quan_net_btl2_vscode`. Hai kết nối lab và app có thể mở song song. Web tiếp tục dùng tài khoản app trong `.env`. Nếu MySQL trên laptop đang tắt, mở Terminal chạy `docker start btl2-vscode-mysql`, sau đó kết nối lại trong SQLTools.

### T2 · §2.2.2, trang 42–45

**Trình bày nhanh.** Mở [06c_t2_trinh_bay.sql](../../database/demo/06c_t2_trinh_bay.sql) trên kết nối lab mới. Làm hai lượt trong cùng tab SQL.

1. Bôi đen **dòng 3–27**, chạy một lần. Khối A tạo một mã thử riêng, thực hiện thêm, sửa, xóa và ghi nhận số liệu trong phiên trước khi hoàn tác. Chuyển sang bước 2 sau khi lượt chạy kết thúc.
2. Bôi đen **dòng 30–44**, chạy một lần. Bảng của khối B có năm dòng. Đọc cột `TongTien` lần lượt **0 → 30.000 → 45.000 → 0 → NULL** và cột `SoDongMon` **0 → 1 → 1 → 0 → 0**. Dòng thứ tư vẫn còn đầu đơn. Ở dòng cuối, `ROLLBACK` đã hoàn tác cả việc tạo đầu đơn.

**Chụp từng hình giống báo cáo.** Cũng dùng file 06c. Bắt đầu lượt mới ở dòng 3. Trong mỗi hàng của bảng dưới, bôi đen vùng thao tác và chạy. Sau đó bôi đen riêng câu đọc ghi ở cột tiếp theo và chạy **trước khi chuyển sang hàng kế tiếp**. Các câu đọc có sẵn ở cuối chính file 06c.

| Hình | Vùng thao tác | Câu đọc | Chỉ vào đâu khi báo cáo |
|---|---|---|---|
| C.11 | 3–4 | 51–53 | DV01 giá 15.000 và mã đơn thử có số đếm 0. |
| 2.12, C.12 | 5–9 | 47–48 | Có một đầu đơn mới, tổng bằng 0. |
| 2.13, C.13 | 11–14 | 47–48 | Thêm hai DV01 giá 15.000. Trigger cộng 30.000 vào đầu đơn. |
| C.14 | 16–19 | 47–48 | Sửa số lượng từ 2 lên 3. Tổng tăng thêm 15.000 và đạt 45.000. |
| C.15 | 21–23 | 47–48 | Xóa dòng DV01. Vẫn thấy mã đơn với tổng 0. |
| C.16 | 25–27 | 47–48 | Lúc này **No data** là kết quả cần chụp. Giao dịch thử đã hoàn tác. |

Giữ cùng kết nối suốt lượt. Nếu mất kết nối, kết nối lại và bắt đầu ở dòng 3. Nếu cần dừng khi giao dịch thử còn mở, chạy riêng `ROLLBACK;` trên chính phiên thử đó. File gốc [06_trigger_t2.sql](../../database/demo/06_trigger_t2.sql) dùng mã đơn cố định. Khi thử nguyên tệp trong SQLTools 0.28.6, các tab trung gian có thể hiện trống. File 06c dùng câu đọc riêng và tạo mã mới ở mỗi lượt.

**Đơn đã khóa · Hình 2.14 và C.17–C.23.** Mở [06b_trigger_t2_sai.sql](../../database/demo/06b_trigger_t2_sai.sql) bằng lab. Mỗi dòng sau là một lần **Run Selected Query**.

1. Chạy **dòng 3**, thấy `DH_P12_01`, `DaTiepNhan`, `DaThanhToan`, tổng **52.000**. Chạy **dòng 4**, thấy ba món DV01, DV02, DV03. Nếu trạng thái hoặc dữ liệu khác, kiểm tra lại schema và seed trước khi thử ghi.
2. Chạy riêng **dòng 6**, rồi **dòng 7**, rồi **dòng 8**. Mỗi thao tác bị MySQL từ chối với `IMMUTABLE_DOCUMENT` (60011). Chụp lỗi **dòng 7** cho Hình 2.14. Nếu thấy `UPDATE command denied`, kiểm tra lại tài khoản ở đầu mục C.
3. Chạy **dòng 11** để chụp C.22, rồi **dòng 10** để chụp C.23. DV01 vẫn có số lượng 1, thành tiền 15.000, và tổng đơn vẫn 52.000. Khi nói, phân biệt trigger BEFORE chặn sửa đơn đã tiếp nhận và trigger AFTER cập nhật tổng trên đơn cho phép sửa.

### Hàm fn_tong_tien_don · §2.4.2, PDF

Trong SQLTools, dùng kết nối runtime hoặc lab. Mở `08_ham.sql`, chạy **riêng dòng 5** rồi **bôi đen và chạy dòng 6–7**. Câu thứ nhất hiển thị chi tiết đơn mẫu. Hãy chỉ vào **đơn giá bán đã lưu trên dòng** và tự cộng trước khi chạy câu gọi hàm.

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

Muốn thử thêm trường hợp đầu đơn rỗng, chạy đến dòng 9 ở lượt chụp từng hình của 06c. Trên cùng kết nối, chạy riêng `SELECT fn_tong_tien_don(@ma_t2) AS TongDonRong;` khi đầu đơn còn tồn tại. Kết quả mong đợi là 0. Tiếp tục từ dòng 11 hoặc hoàn tác lượt thử.

### Màn hình B · §3.2.2, PDF

1. **Mở web cho ca này.** Trong VS Code mở bản luyện tập, kiểm tra `.env` ở thư mục gốc: `DB_HOST` và `DB_PORT` trùng SQLTools, `DB_NAME=quan_net_btl2_vscode`, `DB_USER=quan_net_vscode_app`, `DB_PASSWORD` là mật khẩu **runtime**. Chọn **Run and Debug → BTL2: Chạy web (schema đã cài) → F5**. Nếu vừa đổi .env, dừng rồi chạy lại. Mở địa chỉ Flask in trong terminal (mặc định `http://127.0.0.1:5000`), đăng nhập web bằng `admin` / `MatKhau123!`. Trong SQLTools runtime, chạy `SELECT DATABASE(), CURRENT_USER();` và so với cấu hình vừa mở. Dùng mã hoặc kỳ báo cáo bên dưới để đối chiếu cả kết quả web và SQL. [Cài Python và chuẩn bị .env lần đầu](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc).
2. Ở **Đặt dịch vụ**, chọn kênh **Tại quầy** (web tự bỏ liên kết phiên), chọn **DV01**, nhập **1** rồi bấm **Tạo đơn**. Giao diện tự mở chi tiết và điền mã đơn vừa tạo. Chép mã này vào chỗ `MA_DON_TU_WEB` trong [09b_web_chi_tiet_don.sql](../../database/demo/09b_web_chi_tiet_don.sql), giữ dấu nháy đơn. Chạy câu SELECT trên kết nối app.
3. Chi tiết đơn mới đã mở. Để mở lại đơn cũ, chọn hoặc nhập mã rồi bấm **Đọc đơn**. Làm lần lượt các bước dưới. Sau mỗi thao tác, chạy lại câu SELECT của 09b. Dừng ở 27.000 để chụp web. Muốn chụp đúng bố cục D.3 và D.4, điền cùng mã vào hai câu phần B của [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql), rồi chạy riêng từng câu.

| Thao tác web | Tổng phải thấy trên web và MySQL |
|---|---:|
| Đơn vừa tạo với DV01 × 1 | 15.000 |
| Chọn món DV02 có tên và giá, số lượng 2 → **Thêm dòng** | 39.000 |
| Giữ DV02, đổi số lượng 1 → **Sửa số lượng** | 27.000 |
| Chọn DV02 → **Xóa dòng** | 15.000 |
| Ngay trong **Chi tiết đơn dịch vụ → Xử lý đơn**, kiểm tra mã đã điền rồi bấm **Tiếp nhận đơn** | Nút sửa bị khóa và có lý do. API sửa trả 409 INVALID_STATE. Vẫn còn DV01, tổng 15.000 |

**Lời trình bày phần kiến trúc:** “Trình duyệt gửi POST, PATCH hoặc DELETE đến route `edit_order_line`. Service `edit_line` kiểm tra vai trò, khóa đầu đơn và kiểm tra trạng thái rồi gọi `sp_sua_chi_tiet_don`. Thao tác chi tiết kích hoạt T2 trong cùng giao dịch. Em đọc lại cả hai bảng qua SQLTools để đối chiếu.” Nếu web chặn sau khi tiếp nhận, lỗi có thể xuất phát từ service trước khi tới trigger. Ca SQL trực tiếp trong file 06b chứng minh lớp bảo vệ tại DB.

**Bàn giao chung:** xác nhận mã thử của lượt 06c đã mất sau rollback, `DH_P12_01` vẫn nguyên ba dòng và 52.000 đồng. Ca web tạo một đơn riêng; báo mã đó cho người sau và bấm **Đơn mới** trước lượt tập kế tiếp. Dùng một mã mới cho mỗi lượt, giữ nguyên hai đơn seed mà phần doanh thu sử dụng.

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

- **6–8 phút:** 3 phút T2 đúng/sai, 1–2 phút hàm, 2 phút mở route/service và đối chiếu test. Dành lượt cuối cho màn hình B và đối chiếu đơn web bằng file 09b.
- **3 phút:** chạy khối A rồi khối B trong file 06c, thử một UPDATE bị chặn trong 06b và đọc lại tổng, rồi chạy hai SELECT cuối của file 08. Kết bằng một câu về đường đi từ Flask tới MySQL.

| Giảng viên có thể hỏi | Trả lời bằng ví dụ vừa chạy |
|---|---|
| Vì sao cần trigger khi đã có CHECK? | Tổng đầu đơn phụ thuộc nhiều dòng ở một bảng khác. CHECK trên một dòng chi tiết có thể ràng buộc số lượng; trigger cập nhật đầu đơn sau mỗi thay đổi. |
| Vì sao UPDATE dùng cả OLD và NEW? | Đổi từ 2 lên 3 món giá 15.000 chỉ làm tổng tăng 15.000. Công thức là tổng cũ + giá trị dòng mới − giá trị dòng cũ. |
| Vì sao không lấy giá hiện tại trong bảng dịch vụ khi tính lại tiền? | Đơn giá trên dòng ghi nhận giá lúc bán. Thay đổi giá trong thực đơn về sau không nên làm đổi giá trị đơn đã ghi. |
| Vì sao SQL lab có thể xóa dòng cuối nhưng màn hình B giữ lại DV01? | File lab thử DML trực tiếp để quan sát tổng về 0. Thủ tục sửa qua web có thêm quy tắc đơn phải còn ít nhất một dòng. |
| Hỏi chéo với Nguyễn Phúc Bảo Đạt: vì sao đơn nháp đã có tổng nhưng chưa vào doanh thu ngày? | T2 tính giá trị dòng ở mọi thay đổi hợp lệ của đơn nháp. Thủ tục doanh thu lọc theo lúc thanh toán và lúc hoàn. Có tổng tiền đầu đơn chưa đồng nghĩa quán đã thu tiền. |

**Câu kết:** “Em đã cho thấy số tiền đầu đơn thay đổi đúng sau thêm, sửa, xóa; đơn đã tiếp nhận từ chối thay đổi; và hàm tính lại từ ba dòng độc lập trả đúng 52.000 đồng.”

## Hình và trang PDF đã đối chiếu

Dùng số trang in ở chân trang báo cáo.

| Phần | Hình và trang | Thao tác hoặc tài liệu mở |
|---|---|---|
| T2 | 2.11–2.15, tr. 42–45 | 2.11 là lưu đồ. Chạy 06c và 06b cho 2.12–2.14. Cho 2.15, mở [truy vấn danh mục trigger](../../evidence/dbms/sqltools_20261129/triggers_created.sql) bằng tài khoản được xem metadata trigger. |
| Các bước T2 | C.11–C.16, tr. 82–85 | Chạy bảng “Chụp từng hình” ở mục C. |
| Đơn khóa | C.17–C.23, tr. 85–88 | 06b theo thứ tự dòng 3, 4, 6, 7, 8, 11, 10. |
| Hàm tổng đơn | 2.22–2.25, tr. 55–58 | Mở lưu đồ, chạy 08 dòng 5 rồi 6–7 cho Hình 2.23–2.24 (tr. 57). Hình 2.25 dùng [truy vấn danh mục routine](../../evidence/dbms/routines_20261203/routines_23_24.sql), chạy riêng câu SELECT thứ hai. |
| Màn hình B | 3.4–3.5, tr. 61–62 và D.3–D.5, tr. 92–93 | Mở sơ đồ, chụp web và SQL ở tổng 27.000, sau đó chụp thông báo khóa sau tiếp nhận. |
| Phần thêm | tr. 64–65 và 68–69 | Xem bảng “Thêm 1–4” ở mục C. Khi trình bày Tailscale, dùng cùng mã đơn ở hai máy. Thời gian 1,877 giây là số đo của lượt đã lưu. |

### Giỏ nhiều món và giữ ca T2

Thu ngân hoặc quản lý mở **Đặt dịch vụ → Tại quầy**, chọn DV01 × 1 và DV02 × 2, bấm **Thêm vào đơn** cho từng món. Có thể sửa lượng trong giỏ hoặc bấm **Bỏ**. Bấm **Tạo đơn**, sao mã ở **Chi tiết đơn dịch vụ**. Dùng [SQL đọc đầu và dòng](../../database/demo/09b_web_chi_tiet_don.sql) với đúng mã. Cần thấy 2 dòng, 15.000 + 24.000 = **39.000 đồng** và MaPhien NULL. Giữ nguyên giỏ và mã yêu cầu khi thử gửi lại để kiểm tra không sinh đơn thứ hai. Dùng **Đơn mới** khi chủ ý tạo giao dịch khác.

Muốn trình bày dãy T2 cũ, tạo một đơn chỉ có DV01 × 1, sau đó thêm DV02 × 2 → sửa × 1 → xóa DV02 ở **Chi tiết đơn dịch vụ**. So các tổng theo thứ tự 15.000, 39.000, 27.000, 15.000. Sau tiếp nhận, web khóa nút sửa. Ca SQL T2 bị chặn dùng [06b](../../database/demo/06b_trigger_t2_sai.sql) với đơn đã khóa, chạy từng câu.

## Demo từ laptop của Thành Đạt

[Hướng dẫn bật link HTTPS, thao tác song song và đối chiếu đúng mã đơn trong SQLTools](Laptop_server_demo.md).

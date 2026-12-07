# Demo cá nhân · Nguyễn Phúc Bảo Đạt (2410696)

## A. Phần được giao và các tệp liên quan

Chỉ mục là cấu trúc giúp MySQL tìm các dòng phù hợp. Thủ tục là khối SQL đã đặt tên và gọi bằng CALL. JSON là dạng biểu diễn dữ liệu theo trường và giá trị.


BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.c | Hiện thực các chỉ mục vận hành trên đơn, biên lai, giao dịch ví và ca | [01_indexes.sql](../../database/03_indexes/01_indexes.sql), [02_chi_muc.sql](../../database/demo/02_chi_muc.sql) | Chỉ đúng cột chỉ mục và giải thích phạm vi lọc. Dòng đứng tên demo đo hiệu năng thuộc 2413181 |
| 1.2.b, 1.2.c | Hiện thực Q-P12-02 và Q-P12-03 | [01_operations.sql](../../database/05_queries/01_operations.sql), [demo Q02](../../database/demo/03b_truy_van_q02.sql), [demo Q03](../../database/demo/03c_truy_van_q03.sql) | Q02 chọn 5 món. Q03 trả 9 nhóm, 13 đơn và tổng 482.000 đồng |
| 2.3.a và Demo | Hiện thực và demo thủ tục doanh thu theo ngày | [Nguồn procedure](../../database/06_procedures/05_reports_p12.sql), [ca đúng](../../database/demo/07_bao_cao.sql), [ca sai](../../database/demo/07b_bao_cao_sai.sql) | Thu ròng 67.000, 50.000 và 0. Ngày đảo và 32 ngày đều báo 60001 |
| Phần 3, YC 3 | Phụ trách màn hình C – Doanh thu theo ngày | [SQL đối chiếu](../../database/demo/09_web_doi_chieu.sql) | So cả năm cột trên web với kết quả CALL cho 20–22/10/2026 |

Phần thêm 3 về bộ đo do Nguyễn Thành Đạt (2410709) phụ trách. Phần phân tích kết quả bốn chỉ mục vận hành ở cuối chương 4 do Nguyễn Phúc Bảo Đạt (2410696) thực hiện.

**Dữ liệu và minh chứng.** Bộ cài nạp [danh mục ban đầu](../../database/04_seed/01_reference_data.sql), [kịch bản cơ sở](../../database/04_seed/02_demo_scenarios.sql), rồi [seed bổ sung Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql). Seed là dữ liệu mẫu đã chuẩn bị để các máy cho cùng kết quả. Đối chiếu với [kết quả SQL đã lưu](../../evidence/dbms/vscode_20261121/demo_cli.txt).

## B. Từ dữ liệu đến kết quả

1. **Q02–Q03 (§1.3.2–3, PDF).** Từ bảng dịch vụ, Q02 nối tên nhóm, lọc nhóm/trạng thái/khoảng giá rồi xếp giá giảm dần. Q03 đọc đơn đã thanh toán, nhóm theo ngày **đặt** và kênh. COUNT đếm đơn và SUM cộng tổng tiền từng nhóm.
2. **Bốn chỉ mục vận hành (§1.2, PDF).** Trong tệp chỉ mục, tìm bốn dòng CREATE INDEX cho đơn, biên lai, ví và ca. Đơn và biên lai lọc theo một mốc thời gian. Ví tìm đúng người rồi mới giới hạn khoảng ngày. Với ca trực, kiểm hai đầu để tìm ca giao với khoảng xét. EXPLAIN ANALYZE chạy câu đọc và hiển thị cách MySQL tìm dòng, cùng số dòng và thời gian.
3. **Thủ tục doanh thu (§2.3.1, PDF).** Trong [05_reports_p12.sql](../../database/06_procedures/05_reports_p12.sql), bắt đầu ở `sp_bao_cao_doanh_thu_ngay`; thủ tục tồn kho kế tiếp thuộc Tiến Thành. IF kiểm hai ngày và giới hạn 31 ngày lịch (Hình 2.16 PDF). WHILE xét từng ngày; SUM cộng tiền giờ trên biên lai, tiền đơn theo ngày thanh toán, tiền hoàn theo ngày hoàn. COALESCE đổi tổng trống thành 0. Ngày 20/10 thêm vào mảng một mục có thu ròng 67.000; ngày 22/10 thêm một mục có giá trị 0. SELECT cuối trả **một hàng SQL chứa mảng JSON**.
4. **Màn hình C (§3.2.3, PDF).** Nút Xem báo cáo ở [JavaScript, report-form](../../apps/frontend/src/main.js) gửi hai ngày tới [route get_daily_revenue_report](../../apps/backend/src/routes/read_routes.py). [Service](../../apps/backend/src/services/report_service.py) kiểm quyền và khoảng ngày; [repository get_daily_revenue](../../apps/backend/src/repositories/report_repo.py) gọi thủ tục, lấy hàng qua `stored_results()/fetchall()`, giải mã ô JSON bằng `json.loads`. Route trả dữ liệu về vùng `#report-result`.

## C. Chạy demo và đối chiếu

Mở [hướng dẫn cài đặt và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) nếu máy chưa có schema luyện tập. Khi chạy một câu, chọn đúng kết nối, bôi đen từ đầu câu đến dấu chấm phẩy rồi chọn **Run Selected Query**. Số trang ở mỗi ca là số in ở chân trang PDF.


- Cài sẵn schema, seed, routine theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Chạy `SELECT DATABASE(), CURRENT_USER();` để xác nhận kết nối. Dùng **tài khoản cài đặt trên schema lab mới** cho hai demo Q02 và Q03 vì các script này nạp dữ liệu thử. Dùng **BTL2 runtime** cho các câu đọc và CALL chỉ đọc.
- Mở [dữ liệu truy vấn](../../database/demo/03_du_lieu_truy_van.sql), [truy vấn vận hành](../../database/05_queries/01_operations.sql) và [ca doanh thu](../../database/demo/07_bao_cao.sql). Chạy hai SELECT đầu trong file `07`: cần thấy biên lai BL_P12_01 và hai đơn DH_P12_01/DH_P12_02. Kiểm tra hai đơn đã thanh toán lần lượt 52.000 và 50.000, tiền hoàn đều 0. Khi chạy bằng SQLTools, bôi đen cả câu rồi nhấn **Ctrl+E, Ctrl+E**.

### Thao tác tại lớp

**1. Tái hiện hai kết quả trong PDF.** Mở [03b_truy_van_q02.sql](../../database/demo/03b_truy_van_q02.sql) và [03c_truy_van_q03.sql](../../database/demo/03c_truy_van_q03.sql). Với mỗi tệp, chọn toàn bộ từ `START TRANSACTION` đến `ROLLBACK` và chạy một lượt trên cùng kết nối. Mở thẻ kết quả của `SELECT` để trình bày. Nếu một lượt dừng vì lỗi, chạy `ROLLBACK;` trên chính kết nối đó trước khi thử lại.

| Câu | Tính tay và kết quả |
|---|---|
| Q-P12-02 | Chỉ lần lượt Q2MAX, DV03, DV01, Q2TIE, Q2MIN. Hai giá đúng biên được lấy, còn DV01 đứng trước Q2TIE khi đồng giá. |
| Q-P12-03 | Chỉ hai nhóm của ngày 21/10. Tại quầy có 3 đơn, tổng 115.000 đồng, còn tại máy có 1 đơn, tổng 12.000 đồng. Toàn kỳ có 9 nhóm, 13 đơn và tổng 482.000 đồng. |

> “Q02 lọc thực đơn rồi sắp thứ tự theo giá. Q03 gom đơn đã thanh toán theo **ngày đặt và kênh đặt** để thống kê bán hàng. Kết quả này chưa bao gồm tiền giờ hoặc khoản hoàn.”

**2. Chỉ mục vận hành và thiết kế phép đo (PDF).** Trong [02_chi_muc.sql](../../database/demo/02_chi_muc.sql), chọn lần lượt mỗi khối theo bảng dưới. Chạy `SHOW INDEX` rồi hai dòng EXPLAIN tương ứng. Ví dụ khối thứ hai so sánh cùng một khoảng `ThoiDiemDat` khi loại trừ và khi cho phép chỉ mục. Chỉ vào loại scan, điều kiện lọc, `actual rows` và `Sort` nếu xuất hiện. Seed ít dòng có thể vẫn quét bảng.

| Chỉ mục | Điều kiện thực tế trong file 02 |
|---|---|
| `ix_don_thoi_diem` | Khoảng nửa mở trên `DON_GOI_DICH_VU.ThoiDiemDat` |
| `ix_bien_lai_thanh_toan` | Khoảng nửa mở trên `BIEN_LAI_TIEN_MAY.ThoiDiemThanhToan` |
| `ix_vi_nguoi_thoi_diem` | `MaNguoiChoi` bằng TK02, sau đó lọc khoảng `ThoiDiemGD` |
| `ix_ca_khoang` | `ThoiDiemBatDau < cuối khoảng` và `ThoiDiemKetThuc > đầu khoảng` |

Chỉ phần `CASES` và vòng lặp trong [script benchmark](../../scripts/benchmark_five_indexes.py). Mở JSON kết quả đã lưu để chứng minh mỗi bảng tổng hợp có **30.000 dòng**, mỗi cấu hình đọc **10 lượt**. Trong ca đơn hàng, cả hai lượt trả **720 dòng**. Tệp lưu hash đầu ra để đối chiếu tập kết quả. Script tạo schema tổng hợp riêng và ghi lại kết quả benchmark, nên trên lớp có thể dùng [bản kết quả đã lưu](../../evidence/queries/five_index_benchmark_20261129.json) để giải thích kịch bản.

> “Em chuẩn bị cùng dữ liệu, cùng bộ lọc và cùng truy vấn cho hai lượt. Em kiểm tra số dòng và hash kết quả trước khi so kế hoạch và thời gian. So EXPLAIN trên seed chỉ minh họa đường truy cập.”

**3. Doanh thu theo ngày (PDF).** Với **runtime**, ở [07_bao_cao.sql](../../database/demo/07_bao_cao.sql) chạy hai SELECT nguồn rồi chọn `CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22')`. Mở cột JSON `BaoCaoDoanhThuNgay` trong kết quả:

| Ngày | Thu máy | Thu dịch vụ | Hoàn dịch vụ | Doanh thu ròng |
|---|---:|---:|---:|---:|
| 20/10/2026 | 15.000 | 52.000 | 0 | 67.000 |
| 21/10/2026 | 0 | 50.000 | 0 | 50.000 |
| 22/10/2026 | 0 | 0 | 0 | 0 |

Chọn CALL `'2026-10-01','2026-10-31'` để thấy mảng 31 ngày. Sang [07b_bao_cao_sai.sql](../../database/demo/07b_bao_cao_sai.sql), chạy riêng từng CALL doanh thu. Ba ca ngày đảo, ngày bắt đầu là NULL và kỳ 01/10–01/11 đều báo **60001**, với thông báo tương ứng. Quay lại hai SELECT nguồn và CALL ba ngày để thấy hai đơn, biên lai và ba dòng tổng vẫn khớp.

> “Procedure lặp qua từng ngày, kể cả ngày không phát sinh. Tiền máy và tiền dịch vụ được tính theo thời điểm thanh toán, hoàn dịch vụ tính theo thời điểm hoàn. Ngày 20 thu ròng là 15.000 + 52.000 − 0.”

**Mở web cho ca này.** Trong VS Code mở bản luyện tập, kiểm tra `.env` ở thư mục gốc: `DB_HOST` và `DB_PORT` trùng SQLTools, `DB_NAME=quan_net_btl2_vscode`, `DB_USER=quan_net_vscode_app`, `DB_PASSWORD` là mật khẩu **runtime**. Chọn **Run and Debug → BTL2: Chạy web (schema đã cài) → F5**. Nếu vừa đổi .env, dừng rồi chạy lại. Mở địa chỉ Flask in trong terminal (mặc định `http://127.0.0.1:5000`), đăng nhập web bằng `admin` / `MatKhau123!`. Trong SQLTools runtime, chạy `SELECT DATABASE(), CURRENT_USER();` và so với cấu hình vừa mở. Dùng mã hoặc kỳ báo cáo bên dưới để đối chiếu cả kết quả web và SQL. [Cài Python và chuẩn bị .env lần đầu](Huong_dan_demo_MySQL_SQLTools.md#5-chạy-web-bằng-nút-vs-code-và-đối-chiếu-abc).

**4. Demo màn hình C (PDF).** Sau khi chạy web cùng schema theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md), vào **Báo cáo**, chọn **Doanh thu theo ngày (thủ tục)**, nhập **20–22/10/2026**, bấm **Xem báo cáo**. Đối từng trường với CALL trong [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql). Chỉ đoạn đọc JSON từ CALL trong [report_repo.py](../../apps/backend/src/repositories/report_repo.py). Cả hai nơi dùng cùng procedure.

## D. Kịch bản nói và vấn đáp

- **6–7 phút:** 2 phút Q02/Q03, 1–2 phút chỉ mục và cách đo, 3 phút doanh thu đúng/sai. Chuẩn bị tab C cho lượt trình diễn Phần 3.
- **3 phút:** Chỉ kết quả Q03, chạy CALL ba ngày và ca 32 ngày bị từ chối, rồi giải thích vì sao Q03 và doanh thu ngày dùng mốc thời gian khác nhau.

| Câu hỏi | Trả lời |
|---|---|
| Tại sao có dòng ngày 22/10 dù không có đơn? | Procedure duyệt từng ngày trong khoảng gồm cả hai đầu. SUM không có dòng được chuyển thành 0. |
| Vì sao 01/10–01/11 bị chặn? | Chênh 31 ngày, nhưng tính cả hai đầu thành 32 ngày lịch. |
| Index thời điểm đặt có luôn giúp procedure doanh thu không? | Không. Procedure tổng hợp theo thời điểm thanh toán/hoàn, khác cột thời điểm đặt. Kiểm tra điều kiện và kế hoạch của chính câu truy vấn. |
| Benchmark trên seed có đủ để kết luận chưa? | Seed quá nhỏ và bộ lọc có độ chọn lọc khác. Đối chiếu trên tập lớn giống nhau, kèm plan và số dòng/hash trước khi so thời gian. |
| Hỏi chéo với Nguyễn Hữu Tây: trừ ví tiền máy có được cộng vào doanh thu lần nữa không? | Không cộng lần nữa. Biên lai là nguồn xác nhận khoản thu máy. Dữ liệu ví mô tả cách khách đã thanh toán. |

Minh chứng đã lưu: [CLI](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [lỗi SQLTools](../../evidence/dbms/vscode_20261121/sqltools_errors.txt) · [đối chiếu web C](../../evidence/dbms/vscode_20261121/zip_web.json).

## Ngày không phát sinh

Đăng nhập admin, bấm **Báo cáo**, chọn **Doanh thu theo ngày (thủ tục)**. Chọn hai ngày cùng là 22/10/2026 rồi bấm **Xem báo cáo**. Một dòng, bốn cột tiền bằng 0 ₫. Trong SQLTools runtime, chọn riêng CALL sp_bao_cao_doanh_thu_ngay('2026-10-22','2026-10-22'); và Run Selected Query. So năm trường với bảng web. Thu ngân chỉ có báo cáo tồn kho.

## Hình và trang PDF đã đối chiếu

Số trang in ở chân trang của PDF đã gộp phần sửa.

| Nội dung | Hình | Trang |
|---|---|---|
| Q02, thực đơn | 1.16 | 23 |
| Q03, tổng hợp đơn | 1.17 | 25 |
| Lưu đồ doanh thu | 2.16 | 47 |
| CALL doanh thu theo ngày | 2.17 | 49 |
| Màn hình C | 3.7 | 64 |
| Ngày không phát sinh | D.8 | 96 |

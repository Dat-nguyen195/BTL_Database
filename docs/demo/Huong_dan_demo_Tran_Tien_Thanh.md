# Demo cá nhân · Trần Tiến Thành (2413181)

## A. Phần được giao và các tệp liên quan

Chỉ mục giúp MySQL tìm các dòng theo thứ tự cột đã định. EXPLAIN ANALYZE chạy câu truy vấn và cho biết kế hoạch cùng số liệu thực thi. Cursor là bộ đọc lần lượt từng hàng.


BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.c, 1.1.c Demo | Hiện thực chỉ mục lọc thực đơn và demo đo trước/sau | [DDL](../../database/03_indexes/01_indexes.sql), [EXPLAIN trên seed](../../database/demo/02_chi_muc.sql), [benchmark đã lưu](../../evidence/queries/five_index_benchmark_20261129.json) | Đúng thứ tự bốn cột. Trên tập tổng hợp phép lọc trả cùng 250 dòng với hai kế hoạch khác nhau |
| 1.2.d | Hiện thực Q-P12-04 chấm công, khử trùng theo người và ca | [02_reports.sql](../../database/05_queries/02_reports.sql) | TK03 nhận hai phân công trong CA01 nhưng tính **1 ca/5 giờ** |
| 2.3.b và Demo | Hiện thực và demo thủ tục phân loại tồn kho bằng CURSOR và IF | [Nguồn procedure](../../database/06_procedures/05_reports_p12.sql), [07](../../database/demo/07_bao_cao.sql), [07b](../../database/demo/07b_bao_cao_sai.sql) | Với ngưỡng 10, thấy đủ hàng, sắp hết và hết hàng. Ngưỡng âm báo 60001 |

Mục tồn kho ở đây thuộc Phần 2.3. Màn hình C do Nguyễn Phúc Bảo Đạt (2410696) phụ trách và minh họa thủ tục doanh thu theo ngày.

**Dữ liệu và minh chứng.** Bộ cài nạp [danh mục ban đầu](../../database/04_seed/01_reference_data.sql), [kịch bản cơ sở](../../database/04_seed/02_demo_scenarios.sql), rồi [seed bổ sung Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql). Seed là dữ liệu mẫu đã chuẩn bị để các máy cho cùng kết quả. Đối chiếu với [kết quả SQL đã lưu](../../evidence/dbms/vscode_20261121/demo_cli.txt).

## B. Từ dữ liệu đến kết quả

1. **Chỉ mục thực đơn (§1.2, Bảng 1.5 PDF).** Mở dòng CREATE INDEX ix_dich_vu_filter. Nhóm và trạng thái được so bằng trước, tiếp đến khoảng giá và mã dịch vụ giúp sắp các hàng cùng giá. IGNORE INDEX loại chỉ mục khỏi lựa chọn cho đúng một câu. So kết quả và hai kế hoạch; seed nhỏ có thể vẫn quét cả bảng. Phần thêm về công cụ đo được giao cho Nguyễn Thành Đạt.
2. **Q04 (§1.3.4, PDF).** CA_TRUC lưu thời điểm, PHAN_CONG_TRUC có thể có hai khu cho cùng nhân viên/ca. Truy vấn con lấy DISTINCT cặp nhân viên–ca. Sau khi nối lại ca và lọc kỳ, COUNT đếm ca và SUM cộng thời lượng. TK03 trực ở hai khu trong CA01 vẫn chỉ đóng góp 5 giờ.
3. **Thủ tục tồn kho (§2.3.2, PDF).** Trong [05_reports_p12.sql](../../database/06_procedures/05_reports_p12.sql), tìm `sp_bao_cao_ton_dich_vu`. Thủ tục doanh thu ở phía trên thuộc Bảo Đạt. Với NDV02, ngưỡng 10, IF từ chối ngưỡng âm trước khi mở cursor. SELECT của cursor nối dịch vụ, nhóm và đơn vị. Mỗi FETCH đọc một dịch vụ; tồn 0 vào HetHang trước, còn 1–10 vào SapHet, cao hơn vào DuHang. DV04 có 8 → SapHet; DV05 có 0 → HetHang. Cờ vDone dừng sau dòng cuối. SELECT trả một ô JSON chứa danh sách để hiển thị.

## C. Chạy demo và đối chiếu

Mở [hướng dẫn cài đặt và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) nếu máy chưa có schema luyện tập. Khi chạy một câu, chọn đúng kết nối, bôi đen từ đầu câu đến dấu chấm phẩy rồi chọn **Run Selected Query**. Số trang ở mỗi ca là số in ở chân trang PDF.


- Dựng sẵn schema theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Trong SQLTools chọn **BTL2 runtime**, kiểm tra `SELECT DATABASE(), CURRENT_USER();` rồi mở [02](../../database/demo/02_chi_muc.sql), [03](../../database/demo/03_du_lieu_truy_van.sql), [02_reports](../../database/05_queries/02_reports.sql) và hai file báo cáo. Bôi đen hết câu muốn thực thi rồi nhấn **Ctrl+E, Ctrl+E**.
- Kiểm tra seed NDV02 còn DV02 (100), DV04 (8), DV05 (0), DV06 (45). Kiểm tra TK03 có hai hàng phân công CA01 ở KV01 và KV02. Mở sẵn [ảnh EXPLAIN trước/sau](../../evidence/dbms/sqltools_20261129/) và [JSON benchmark](../../evidence/queries/five_index_benchmark_20261129.json).

### Thao tác tại lớp

**1. Chỉ mục thực đơn (PDF).** Mở [02_chi_muc.sql](../../database/demo/02_chi_muc.sql), dùng **runtime**, chạy ba câu ở khối đầu theo thứ tự: `SHOW INDEX FROM DICH_VU`, EXPLAIN có `IGNORE INDEX`, EXPLAIN cho optimizer tự chọn. Đọc `Seq_in_index` và `Column_name`: `MaNhomDV → TrangThaiKinhDoanh → GiaBanHienHanh → MaDichVu`. Bỏ chỉ mục trong riêng câu thử giúp so kế hoạch mà giữ nguyên DDL. Với NDV02 đang bán và giá 10.000–30.000, trên seed có DV02, DV05 và DV04 theo giá tăng dần. DV05 tồn bằng 0 nhưng câu lọc chỉ xét trạng thái kinh doanh và giá. Có thể chạy riêng SELECT ở câu cuối bằng cách bỏ tiền tố EXPLAIN để nhìn rõ ba dòng.

Mở JSON, tìm `ix_dich_vu_filter` và đọc `before.plan`, `after.plan`. Phép đo đã lưu dùng nhóm **N01 trên 30.000 dòng tổng hợp**, khác mã NDV02 của seed. Chỉ đường quét/sắp xếp trước và chỗ dùng chỉ mục sau. Cả hai trả **250 dòng** với cùng hash đầu ra, thời gian trung bình ở mean_ms trong JSON ngày 29/11 qua **10 lượt** đo trong hồ sơ đã lưu. Có thể mở thêm kế hoạch theo khoảng ngày của `ix_don_thoi_diem` từ cùng bộ minh chứng để trả lời về chỉ mục vận hành của Nguyễn Phúc Bảo Đạt.

> “Hai cột đầu là điều kiện bằng. Cột giá tiếp theo dùng để lấy một khoảng. Thứ tự giá rồi mã món phù hợp với thứ tự yêu cầu trong phép thử. Em đối chiếu cùng tập kết quả trước khi so kế hoạch và thời gian.”

**2. Q-P12-04 (PDF).** Với **runtime**, trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql) chạy SELECT của `CA_TRUC` và `PHAN_CONG_TRUC`, rồi mở [02_reports.sql](../../database/05_queries/02_reports.sql) và chọn **chỉ SELECT đầu**. Tính tay:

| Nhân viên | Phân công nguồn | Kết quả Q04 |
|---|---|---:|
| TK03 | CA01, 07:00–12:00, ở cả KV01 và KV02 | 1 ca/5 giờ |
| TK07 | CA02 12:00–17:00 và CA03 17:00–22:00 | 2 ca/10 giờ |
| TK01 | CA02 | 1 ca/5 giờ |

> “Subquery lấy DISTINCT cặp nhân viên và ca trước khi JOIN để cộng phút. Chỉ dùng COUNT DISTINCT ở ngoài thì số ca đúng nhưng SUM thời lượng TK03 vẫn dễ bị nhân đôi.”

**3. Phân loại tồn kho (PDF).** Với **runtime**, trong [07_bao_cao.sql](../../database/demo/07_bao_cao.sql) chạy hai câu cuối: SELECT tồn NDV02, rồi CALL `sp_bao_cao_ton_dich_vu('NDV02',10)`. Mở cột JSON `BaoCaoTonDichVu` và đối chiếu:

| Mã | Tồn | Phân loại |
|---|---:|---|
| DV02 | 100 | `DuHang` |
| DV04 | 8 | `SapHet` |
| DV05 | 0 | `HetHang` |
| DV06 | 45 | `DuHang` dù `NgungKinhDoanh` |

Trong [07b_bao_cao_sai.sql](../../database/demo/07b_bao_cao_sai.sql), chọn **chỉ CALL cuối** với ngưỡng `-1`. Kỳ vọng **60001** `INVALID_INPUT: Nguong ton phai la so khong am`. Chạy lại SELECT tồn và CALL với ngưỡng 10 để chứng minh dữ liệu và kết quả vẫn nguyên. Các bước chỉ đọc nên không phải dọn giữa hai người. Nếu người trước đã thực hành xuất/nhập kho, dùng schema seed sạch hoặc đối chiếu tồn hiện tại trước khi nói con số.

> “Kiểm tra ngưỡng trước khi mở cursor. Trong mỗi lượt FETCH, tồn 0 là hết hàng. Tồn dương và không vượt ngưỡng là sắp hết. Trạng thái còn bán được hiển thị riêng và không quyết định phân loại tồn.”

## D. Kịch bản nói và vấn đáp

- **6–7 phút:** 2 phút thứ tự cột và EXPLAIN, 2 phút khử trùng ca và tính TK03, 2 phút tồn kho đúng/sai, 1 phút hỏi chéo.
- **3 phút:** Mở hai plan đã lưu của chỉ mục thực đơn, trình bày Q04 với TK03, CALL tồn kho và chạy thử ngưỡng âm.

| Câu hỏi | Trả lời |
|---|---|
| Vì sao cột nhóm/trạng thái đứng trước cột giá? | Hai cột đầu cho điều kiện bằng. Sau khi giới hạn được nhóm, MySQL có thể duyệt một khoảng trên giá. |
| `IGNORE INDEX` có xóa chỉ mục khỏi bảng không? | Không, nó loại chỉ mục khỏi lựa chọn của riêng câu thử. SHOW INDEX vẫn thấy chỉ mục. |
| Vì sao TK03 ở hai khu chỉ tính một ca? | Thời lượng gắn với ca. DISTINCT cặp nhân viên–ca xử lý trước khi cộng phút. |
| DV05 hết hàng nhưng vẫn đang kinh doanh có mâu thuẫn không? | Hai thuộc tính khác nhau. Một cái là trạng thái danh mục, cái kia được tính từ số lượng thực tế. |
| Hỏi chéo với Nguyễn Minh Đạt: nếu xóa KV01 đang có phân công thì Q04 còn đúng không? | Procedure chặn xóa vì còn phụ thuộc và FK giúp bảo vệ dữ liệu. Q04 vẫn thấy các phân công cần thiết cho TK03 và TK07. |

Minh chứng đã lưu: [CLI](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [các lượt đo tổng hợp](../../evidence/queries/five_index_benchmark_20261129.json) · [ca Q04 và tồn kho](../../tests/sql/test_p12_database.py).

## Hình và trang PDF đã đối chiếu

Số trang in ở chân trang của PDF build ngày 29/11.

| Nội dung | Hình | Trang |
|---|---|---|
| Chỉ mục trước khi thêm | 1.3 | 12 |
| Q04, ca trực | 1.18 | 27 |
| Lưu đồ tồn kho | 2.18 | 49 |
| CALL phân loại tồn kho | 2.19 | 51 |

# Demo cá nhân · Trần Tiến Thành (2413181)

BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.c, 1.1.c Demo | Hiện thực chỉ mục lọc thực đơn và demo đo trước/sau | [DDL](../../database/03_indexes/01_indexes.sql), [EXPLAIN trên seed](../../database/demo/02_chi_muc.sql), [benchmark đã lưu](../../evidence/queries/five_index_benchmark.json) | Đúng thứ tự bốn cột. Trên tập tổng hợp phép lọc trả cùng 250 dòng với hai kế hoạch khác nhau |
| 1.2.d | Hiện thực Q-P12-04 chấm công, khử trùng theo người và ca | [02_reports.sql](../../database/05_queries/02_reports.sql) | TK03 nhận hai phân công trong CA01 nhưng tính **1 ca/5 giờ** |
| 2.3.b và Demo | Hiện thực và demo thủ tục phân loại tồn kho bằng CURSOR và IF | [Nguồn procedure](../../database/06_procedures/05_reports_p12.sql), [07](../../database/demo/07_bao_cao.sql), [07b](../../database/demo/07b_bao_cao_sai.sql) | Với ngưỡng 10, thấy đủ hàng, sắp hết và hết hàng. Ngưỡng âm báo 60001 |

Phần 3 chưa có người đứng tên A/B/C. Mục tồn kho ở đây là thủ tục Phần 2.3. Kịch bản web C kiểm tra thủ tục doanh thu theo ngày.

## Trước buổi học

- Dựng sẵn schema theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Trong SQLTools chọn **BTL2 runtime**, kiểm tra `SELECT DATABASE(), CURRENT_USER();` rồi mở [02](../../database/demo/02_chi_muc.sql), [03](../../database/demo/03_du_lieu_truy_van.sql), [02_reports](../../database/05_queries/02_reports.sql) và hai file báo cáo. Bôi đen hết câu muốn thực thi rồi nhấn **Ctrl+E, Ctrl+E**.
- Kiểm tra seed NDV02 còn DV02 (100), DV04 (8), DV05 (0), DV06 (45). Kiểm tra TK03 có hai hàng phân công CA01 ở KV01 và KV02. Mở sẵn [ảnh EXPLAIN trước/sau](../../evidence/dbms/index5_20261120/) và [JSON benchmark](../../evidence/queries/five_index_benchmark.json).

## Tại lớp

**1. Chỉ mục thực đơn.** Mở [02_chi_muc.sql](../../database/demo/02_chi_muc.sql), dùng **runtime**, chạy ba câu ở khối đầu theo thứ tự: `SHOW INDEX FROM DICH_VU`, EXPLAIN có `IGNORE INDEX`, EXPLAIN cho optimizer tự chọn. Đọc `Seq_in_index` và `Column_name`: `MaNhomDV → TrangThaiKinhDoanh → GiaBanHienHanh → MaDichVu`. Bỏ chỉ mục trong riêng câu thử giúp so kế hoạch mà giữ nguyên DDL. Với NDV02 đang bán và giá 10.000–30.000, trên seed có DV02, DV05 và DV04 theo giá tăng dần. DV05 tồn bằng 0 nhưng câu lọc chỉ xét trạng thái kinh doanh và giá. Có thể chạy riêng SELECT ở câu cuối bằng cách bỏ tiền tố EXPLAIN để nhìn rõ ba dòng.

Mở JSON, tìm `ix_dich_vu_filter` và đọc `before.plan`, `after.plan`. Phép đo đã lưu dùng nhóm **N01 trên 30.000 dòng tổng hợp**, khác mã NDV02 của seed. Chỉ đường quét/sắp xếp trước và chỗ dùng chỉ mục sau. Cả hai trả **250 dòng** với cùng hash đầu ra, trung bình **5,968 ms → 2,152 ms** qua **10 lượt** đo trong hồ sơ đã lưu. Có thể mở thêm kế hoạch theo khoảng ngày của `ix_don_thoi_diem` từ cùng bộ minh chứng để trả lời về chỉ mục vận hành của Nguyễn Phúc Bảo Đạt.

> “Hai cột đầu là điều kiện bằng. Cột giá tiếp theo dùng để lấy một khoảng. Thứ tự giá rồi mã món phù hợp với thứ tự yêu cầu trong phép thử. Em đối chiếu cùng tập kết quả trước khi so kế hoạch và thời gian.”

**2. Q-P12-04.** Với **runtime**, trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql) chạy SELECT của `CA_TRUC` và `PHAN_CONG_TRUC`, rồi mở [02_reports.sql](../../database/05_queries/02_reports.sql) và chọn **chỉ SELECT đầu**. Tính tay:

| Nhân viên | Phân công nguồn | Kết quả Q04 |
|---|---|---:|
| TK03 | CA01, 07:00–12:00, ở cả KV01 và KV02 | 1 ca/5 giờ |
| TK07 | CA02 12:00–17:00 và CA03 17:00–22:00 | 2 ca/10 giờ |
| TK01 | CA02 | 1 ca/5 giờ |

> “Subquery lấy DISTINCT cặp nhân viên và ca trước khi JOIN để cộng phút. Chỉ dùng COUNT DISTINCT ở ngoài thì số ca đúng nhưng SUM thời lượng TK03 vẫn dễ bị nhân đôi.”

**3. Phân loại tồn kho.** Với **runtime**, trong [07_bao_cao.sql](../../database/demo/07_bao_cao.sql) chạy hai câu cuối: SELECT tồn NDV02, rồi CALL `sp_bao_cao_ton_dich_vu('NDV02',10)`. Mở cột JSON `BaoCaoTonDichVu` và đối chiếu:

| Mã | Tồn | Phân loại |
|---|---:|---|
| DV02 | 100 | `DuHang` |
| DV04 | 8 | `SapHet` |
| DV05 | 0 | `HetHang` |
| DV06 | 45 | `DuHang` dù `NgungKinhDoanh` |

Trong [07b_bao_cao_sai.sql](../../database/demo/07b_bao_cao_sai.sql), chọn **chỉ CALL cuối** với ngưỡng `-1`. Kỳ vọng **60001** `INVALID_INPUT: Nguong ton phai la so khong am`. Chạy lại SELECT tồn và CALL với ngưỡng 10 để chứng minh dữ liệu và kết quả vẫn nguyên. Các bước chỉ đọc nên không phải dọn giữa hai người. Nếu người trước đã thực hành xuất/nhập kho, dùng schema seed sạch hoặc đối chiếu tồn hiện tại trước khi nói con số.

> “Kiểm tra ngưỡng trước khi mở cursor. Trong mỗi lượt FETCH, tồn 0 là hết hàng. Tồn dương và không vượt ngưỡng là sắp hết. Trạng thái còn bán được hiển thị riêng và không quyết định phân loại tồn.”

## Kịch bản và vấn đáp

- **6–7 phút:** 2 phút thứ tự cột và EXPLAIN, 2 phút khử trùng ca và tính TK03, 2 phút tồn kho đúng/sai, 1 phút hỏi chéo.
- **3 phút:** Mở hai plan đã lưu của chỉ mục thực đơn, trình bày Q04 với TK03, CALL tồn kho và chạy thử ngưỡng âm.

| Câu hỏi | Trả lời |
|---|---|
| Vì sao cột nhóm/trạng thái đứng trước cột giá? | Hai cột đầu cho điều kiện bằng. Sau khi giới hạn được nhóm, MySQL có thể duyệt một khoảng trên giá. |
| `IGNORE INDEX` có xóa chỉ mục khỏi bảng không? | Không, nó loại chỉ mục khỏi lựa chọn của riêng câu thử. SHOW INDEX vẫn thấy chỉ mục. |
| Vì sao TK03 ở hai khu chỉ tính một ca? | Thời lượng gắn với ca. DISTINCT cặp nhân viên–ca xử lý trước khi cộng phút. |
| DV05 hết hàng nhưng vẫn đang kinh doanh có mâu thuẫn không? | Hai thuộc tính khác nhau. Một cái là trạng thái danh mục, cái kia được tính từ số lượng thực tế. |
| Hỏi chéo với Nguyễn Minh Đạt: nếu xóa KV01 đang có phân công thì Q04 còn đúng không? | Procedure chặn xóa vì còn phụ thuộc và FK giúp bảo vệ dữ liệu. Q04 vẫn thấy các phân công cần thiết cho TK03 và TK07. |

Minh chứng đã lưu: [CLI](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [các lượt đo tổng hợp](../../evidence/queries/five_index_benchmark.json) · [ca Q04 và tồn kho](../../tests/sql/test_p12_database.py).

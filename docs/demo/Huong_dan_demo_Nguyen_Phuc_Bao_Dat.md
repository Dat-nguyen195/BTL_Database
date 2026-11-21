# Demo cá nhân · Nguyễn Phúc Bảo Đạt (2410696)

BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.c | Hiện thực các chỉ mục vận hành trên đơn, biên lai, giao dịch ví và ca | [01_indexes.sql](../../database/03_indexes/01_indexes.sql), [02_chi_muc.sql](../../database/demo/02_chi_muc.sql) | Chỉ đúng cột chỉ mục và giải thích phạm vi lọc. Dòng đứng tên demo đo hiệu năng thuộc 2413181 |
| 1.2.b, 1.2.c | Hiện thực Q-P12-02 và Q-P12-03 | [01_operations.sql](../../database/05_queries/01_operations.sql) | Thực đơn: DV03 trước DV01. Doanh số theo ngày đặt: 50.000 và 52.000 đồng |
| 2.3.a và Demo | Hiện thực và demo thủ tục doanh thu theo ngày | [Nguồn procedure](../../database/06_procedures/05_reports_p12.sql), [ca đúng](../../database/demo/07_bao_cao.sql), [ca sai](../../database/demo/07b_bao_cao_sai.sql) | Thu ròng 67.000, 50.000 và 0. Ngày đảo và 32 ngày đều báo 60001 |
| Thêm 3 | Kịch bản dữ liệu và benchmark chỉ mục | [Seed Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql), [script benchmark](../../scripts/benchmark_five_indexes.py), [kết quả đã lưu](../../evidence/queries/five_index_benchmark.json) | Giải thích dataset tổng hợp, hai lượt so sánh cùng truy vấn và đối chiếu số dòng/hash đầu ra |

Màn hình C là phần ôn nối thủ tục với web. Bảng kê chưa xác nhận người phụ trách C hoặc hai màn hình còn lại.

## Trước buổi học

- Cài sẵn schema, seed, routine theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Trong SQLTools chọn **BTL2 runtime** đúng schema luyện tập. Chạy `SELECT DATABASE(),CURRENT_USER();`. Các ca cá nhân dưới đây đều đọc hoặc CALL thủ tục chỉ đọc.
- Mở [dữ liệu truy vấn](../../database/demo/03_du_lieu_truy_van.sql), [truy vấn vận hành](../../database/05_queries/01_operations.sql) và [ca doanh thu](../../database/demo/07_bao_cao.sql). Chạy hai SELECT đầu trong file `07`: cần thấy biên lai BL_P12_01 và hai đơn DH_P12_01/DH_P12_02. Kiểm tra hai đơn đã thanh toán lần lượt 52.000 và 50.000, tiền hoàn đều 0. Khi chạy bằng SQLTools, bôi đen cả câu rồi nhấn **Ctrl+E, Ctrl+E**.

## Tại lớp

**1. Hai truy vấn, hai màn hình nghiệp vụ.** Trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql), chọn SELECT từ `DICH_VU`, rồi chọn SELECT từ `DON_GOI_DICH_VU` để thấy dữ liệu gốc. Sang [01_operations.sql](../../database/05_queries/01_operations.sql), chọn lần lượt câu thứ hai và thứ ba.

| Câu | Tính tay và kết quả |
|---|---|
| Q-P12-02 | Lọc NDV01 đang kinh doanh trong khoảng 10.000–50.000: chỉ DV01 giá 15.000 và DV03 giá 25.000. Sắp giá giảm dần nên DV03 đứng trước DV01. DV02 giá 12.000 nhưng thuộc NDV02 |
| Q-P12-03 | Ngày đặt 21/10: một đơn tại quầy, `SUM = 50.000`. Ngày đặt 20/10: một đơn tại quầy, `SUM = 52.000`. Hai dòng lần lượt hiện 21/10 rồi 20/10. Chỉ xét `DaThanhToan` |

> “Q02 lọc thực đơn rồi sắp thứ tự theo giá. Q03 gom đơn đã thanh toán theo **ngày đặt và kênh đặt** để thống kê bán hàng. Kết quả này chưa bao gồm tiền giờ hoặc khoản hoàn.”

**2. Chỉ mục vận hành và thiết kế phép đo.** Trong [02_chi_muc.sql](../../database/demo/02_chi_muc.sql), chọn lần lượt mỗi khối theo bảng dưới. Chạy `SHOW INDEX` rồi hai dòng EXPLAIN tương ứng. Ví dụ khối thứ hai so sánh cùng một khoảng `ThoiDiemDat` khi loại trừ và khi cho phép chỉ mục. Chỉ vào loại scan, điều kiện lọc, `actual rows` và `Sort` nếu xuất hiện. Seed ít dòng có thể vẫn quét bảng.

| Chỉ mục | Điều kiện thực tế trong file 02 |
|---|---|
| `ix_don_thoi_diem` | Khoảng nửa mở trên `DON_GOI_DICH_VU.ThoiDiemDat` |
| `ix_bien_lai_thanh_toan` | Khoảng nửa mở trên `BIEN_LAI_TIEN_MAY.ThoiDiemThanhToan` |
| `ix_vi_nguoi_thoi_diem` | `MaNguoiChoi` bằng TK02, sau đó lọc khoảng `ThoiDiemGD` |
| `ix_ca_khoang` | `ThoiDiemBatDau < cuối khoảng` và `ThoiDiemKetThuc > đầu khoảng` |

Chỉ phần `CASES` và vòng lặp trong [script benchmark](../../scripts/benchmark_five_indexes.py). Mở JSON kết quả đã lưu để chứng minh mỗi bảng tổng hợp có **30.000 dòng**, mỗi cấu hình đọc **10 lượt**. Trong ca đơn hàng, cả hai lượt trả **720 dòng**. Tệp lưu hash đầu ra để đối chiếu tập kết quả. Script tạo schema tổng hợp riêng và ghi lại kết quả benchmark, nên trên lớp có thể dùng [bản kết quả đã lưu](../../evidence/queries/five_index_benchmark.json) để giải thích kịch bản.

> “Em chuẩn bị cùng dữ liệu, cùng bộ lọc và cùng truy vấn cho hai lượt. Em kiểm tra số dòng và hash kết quả trước khi so kế hoạch và thời gian. So EXPLAIN trên seed chỉ minh họa đường truy cập.”

**3. Doanh thu theo ngày.** Với **runtime**, ở [07_bao_cao.sql](../../database/demo/07_bao_cao.sql) chạy hai SELECT nguồn rồi chọn `CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22')`. Mở cột JSON `BaoCaoDoanhThuNgay` trong kết quả:

| Ngày | Thu máy | Thu dịch vụ | Hoàn dịch vụ | Doanh thu ròng |
|---|---:|---:|---:|---:|
| 20/10/2026 | 15.000 | 52.000 | 0 | 67.000 |
| 21/10/2026 | 0 | 50.000 | 0 | 50.000 |
| 22/10/2026 | 0 | 0 | 0 | 0 |

Chọn CALL `'2026-10-01','2026-10-31'` để thấy mảng 31 ngày. Sang [07b_bao_cao_sai.sql](../../database/demo/07b_bao_cao_sai.sql), chạy riêng hai CALL doanh thu. Ngày đảo báo **60001** với thông báo ngày bắt đầu phải nhỏ hơn hoặc bằng ngày kết thúc. Khoảng 01/10–01/11 cũng **60001**, lý do vượt 31 ngày lịch. Quay lại SELECT biên lai/đơn và CALL ba ngày: dữ liệu và ba dòng tổng vẫn nguyên. Các thủ tục này chỉ đọc. Khi bàn giao, hai đơn và biên lai seed còn nguyên, không cần dọn dữ liệu.

> “Procedure lặp qua từng ngày, kể cả ngày không phát sinh. Tiền máy và tiền dịch vụ được tính theo thời điểm thanh toán, hoàn dịch vụ tính theo thời điểm hoàn. Ngày 20 thu ròng là 15.000 + 52.000 − 0.”

**Ôn hỏi chéo C.** Sau khi chạy web cùng schema theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md), vào **Báo cáo**, chọn **Doanh thu theo ngày (thủ tục)**, nhập **20–22/10/2026**, bấm **Xem báo cáo**. Đối từng trường với CALL trong [09_web_doi_chieu.sql](../../database/demo/09_web_doi_chieu.sql). Chỉ đoạn đọc JSON từ CALL trong [report_repo.py](../../apps/backend/src/repositories/report_repo.py). Cả hai nơi dùng cùng procedure.

## Kịch bản và vấn đáp

- **6–7 phút:** 2 phút Q02/Q03, 1–2 phút chỉ mục và cách đo, 3 phút doanh thu đúng/sai. Mở tab C nếu được hỏi.
- **3 phút:** Chỉ kết quả Q03, chạy CALL ba ngày và ca 32 ngày bị từ chối, rồi giải thích vì sao Q03 và doanh thu ngày dùng mốc thời gian khác nhau.

| Câu hỏi | Trả lời |
|---|---|
| Tại sao có dòng ngày 22/10 dù không có đơn? | Procedure duyệt từng ngày trong khoảng gồm cả hai đầu. SUM không có dòng được chuyển thành 0. |
| Vì sao 01/10–01/11 bị chặn? | Chênh 31 ngày, nhưng tính cả hai đầu thành 32 ngày lịch. |
| Index thời điểm đặt có luôn giúp procedure doanh thu không? | Không. Procedure tổng hợp theo thời điểm thanh toán/hoàn, khác cột thời điểm đặt. Kiểm tra điều kiện và kế hoạch của chính câu truy vấn. |
| Benchmark trên seed có đủ để kết luận chưa? | Seed quá nhỏ và bộ lọc có độ chọn lọc khác. Đối chiếu trên tập lớn giống nhau, kèm plan và số dòng/hash trước khi so thời gian. |
| Hỏi chéo với Nguyễn Hữu Tây: trừ ví tiền máy có được cộng vào doanh thu lần nữa không? | Không cộng lần nữa. Biên lai là nguồn xác nhận khoản thu máy. Dữ liệu ví mô tả cách khách đã thanh toán. |

Minh chứng đã lưu: [CLI](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [lỗi SQLTools](../../evidence/dbms/vscode_20261121/sqltools_errors.txt) · [đối chiếu web C](../../evidence/dbms/vscode_20261121/zip_web.json).

# Demo cá nhân · Nguyễn Hữu Tây (2413095)

## A. Phần được giao và các tệp liên quan

Khóa ngoại (FK) buộc một mã ở bảng con trỏ đến bản ghi có thật ở bảng cha. Trigger là đoạn SQL MySQL tự gọi khi có thao tác trên bảng. Hàm trả về một giá trị để đọc bằng SELECT.


BTL2 Hệ Cơ sở dữ liệu · L09 · Nhóm 09 · Đóng góp 20%. [Phân công theo MSSV](../report/latex/team_assignments.json) · [PDF, Phụ lục E](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf).

| Mã mục | Nhiệm vụ được giao | Nguồn | Kết quả cần chứng minh |
|---|---|---|---|
| 1.1.a, 1.1.b | Hiện thực 11 bảng dịch vụ, kho, ca trực, ví và các khóa ngoại | [Dịch vụ](../../database/01_schema/03_services.sql), [kho](../../database/01_schema/04_inventory.sql), [ca và ví](../../database/01_schema/05_staff_wallet.sql), [FK](../../database/02_constraints/01_constraints.sql) | 6 + 2 + 3 bảng. FK từ M01 đến nhóm máy chặn mã không tồn tại |
| 1.2.e | Hiện thực Q-P12-05 có hai cấp lồng và AVG | [02_reports.sql](../../database/05_queries/02_reports.sql) | Trung bình 175.000 đồng, chỉ TK09 vượt ngưỡng |
| 2.2.a và Demo | Hiện thực và demo T1 bảo vệ biên lai tiền máy đã thanh toán | [Nguồn trigger](../../database/08_triggers/01_history.sql), [ca đúng](../../database/demo/05_trigger_t1.sql), [ca sai](../../database/demo/05b_trigger_t1_sai.sql) | Biên lai chưa trả sửa/xóa được. Biên lai đã trả báo 60011 |
| 2.4.a và Demo | Hiện thực và demo hàm chi ví ròng | [Nguồn hàm](../../database/07_functions/02_functions_p12.sql), [08_ham.sql](../../database/demo/08_ham.sql) | TK02 trả 15.000 đồng. Mã hội viên không tồn tại trả NULL |

Các câu ôn về Phần 3 dùng để trả lời chéo. Xem người phụ trách A/B/C trong [runbook](runbook.md#khi-trình-bày).

**Dữ liệu và minh chứng.** Bộ cài nạp [danh mục ban đầu](../../database/04_seed/01_reference_data.sql), [kịch bản cơ sở](../../database/04_seed/02_demo_scenarios.sql), rồi [seed bổ sung Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql). Seed là dữ liệu mẫu đã chuẩn bị để các máy cho cùng kết quả. Đối chiếu với [kết quả SQL đã lưu](../../evidence/dbms/vscode_20261121/demo_cli.txt).

## B. Từ dữ liệu đến kết quả

1. **Bảng và FK (§1.1, PDF).** Theo đường từ một dòng món trong CHI_TIET_GOI_DICH_VU lên đơn và dịch vụ. Tệp ràng buộc chứa các FOREIGN KEY sau khi các bảng đã được tạo. Ca minh họa trên M01 đặt mã nhóm máy không tồn tại để thấy MySQL bảo vệ cùng nguyên tắc.
2. **Q05 (§1.3.5, PDF; Hình B.5 PDF).** Đọc từ truy vấn trong ra ngoài. DISTINCT lấy mã người có giao dịch thành công trong khoảng xét. IN chọn mỗi người một lần trong bảng hội viên để AVG tính trung bình **số dư**. Truy vấn ngoài so số dư của từng hội viên với ngưỡng đó. Hai giao dịch của TK02 vẫn chỉ đóng góp một số dư 100.000.
3. **T1 (§2.2.1, PDF).** Hai trigger BEFORE UPDATE/DELETE đọc OLD, tức bản ghi trước thao tác. Biên lai ChuaThanhToan đi tiếp; DaThanhToan phát SIGNAL 60011 để giữ chứng từ đã thu tiền. Trong giao dịch thử, các SELECT thấy thay đổi vừa ghi trên cùng kết nối; ROLLBACK hủy cả việc tạo phiên.
4. **Chi ví ròng (§2.4.1, PDF hiện hành).** Trong [02_functions_p12.sql](../../database/07_functions/02_functions_p12.sql), `fn_tong_chi_vi_rong` nhận mã hội viên và hai mốc thời gian. Hàm kiểm hội viên và khoảng ngày, mở cursor (bộ đọc lần lượt từng hàng). Mỗi FETCH lấy một giao dịch thành công trong khoảng gồm đầu, loại cuối. Nạp tiền giữ nguyên tổng; phí máy/dịch vụ được cộng, hoàn tiền được trừ. Với TK02, nạp 50.000 rồi trừ máy 15.000 cho kết quả 15.000. Khi hết hàng, cờ kết thúc cho vòng lặp thoát. Hàm tổng đơn kế tiếp do Thành Đạt phụ trách.

## C. Chạy demo và đối chiếu

Mở [hướng dẫn cài đặt và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) nếu máy chưa có schema luyện tập. Khi chạy một câu, chọn đúng kết nối, bôi đen từ đầu câu đến dấu chấm phẩy rồi chọn **Run Selected Query**. Số trang ở mỗi ca là số in ở chân trang PDF.


- Chuẩn bị schema/seed theo [hướng dẫn chung](Huong_dan_demo_MySQL_SQLTools.md). Mở SQLTools **runtime** để đọc và gọi hàm, **lab** để chạy ca FK và T1. Chạy `SELECT DATABASE(), CURRENT_USER();` trước khi ghi. Với từng câu SQLTools, bôi đen hết câu rồi nhấn **Ctrl+E, Ctrl+E**.
- Trên schema luyện tập, kiểm tra M01 thuộc `VIP`, M04 và nhân viên TK03 tồn tại, `BL_P12_01` đã thanh toán. Kiểm tra hai mã thử `SELECT COUNT(*) FROM PHIEN_SU_DUNG WHERE MaPhien='P_SQL_T1';` và `SELECT COUNT(*) FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';`: cả hai bằng 0. Các số ví ở dưới áp dụng cho seed sạch.

### Thao tác tại lớp

**1. Khóa ngoại (PDF).** Trong SQLTools **lab**, mở [01b_check_sai.sql](../../database/demo/01b_check_sai.sql). Chạy SELECT đầu. Chọn **chỉ UPDATE đặt `MaNhomMay='ZZ_NO'`**, đọc lỗi FK **SQLSTATE 23000**. Lượt MySQL 8.0.46 ghi **1216** bằng lab và **1452** bằng quyền cài đặt; dùng runtime có thể dừng ở **1142** do thiếu quyền UPDATE. Chạy lại SELECT và đọc `MaNhomMay='VIP'` của M01. Mở [01_constraints.sql](../../database/02_constraints/01_constraints.sql), tìm `fk_may_tram_0` và chỉ quan hệ tới `NHOM_MAY`. Để minh họa FK trong phần mình hiện thực, tìm thêm FK từ bảng chi tiết đến đầu đơn trong cùng tệp.

> “FK giữ cho mỗi dòng con tham chiếu tới bản ghi cha có thật. MySQL báo lỗi với mã nhóm giả nên M01 vẫn thuộc VIP.”

**2. Q-P12-05 (PDF).** Chuyển **runtime**. Trong [03_du_lieu_truy_van.sql](../../database/demo/03_du_lieu_truy_van.sql), chọn SELECT cuối về giao dịch ví và SELECT ngay trước nó về số dư hội viên. Chỉ TK02 xuất hiện hai lần và TK09 một lần. Sau đó chọn **SELECT thứ hai, Q-P12-05** trong [02_reports.sql](../../database/05_queries/02_reports.sql), kể cả hai subquery lồng bên trong.

| Bước truy vấn | Tính tay trên seed |
|---|---|
| Lọc giao dịch thành công trong khoảng rồi lấy danh sách mã hội viên | TK02 và TK09. TK02 có nhiều giao dịch nhưng chỉ là một hội viên |
| Tính AVG trên số dư của hai hội viên | `(100.000 + 250.000) / 2 = 175.000` |
| Lọc tập hội viên ở truy vấn ngoài | Chỉ TK09 có 250.000 > 175.000. TK10 có 50.000 nên bị loại |

> “Subquery trong cùng chọn hội viên có giao dịch thành công. Subquery kế tiếp tính trung bình số dư của nhóm đó. Truy vấn ngoài so tất cả hội viên với ngưỡng, nên mốc là số dư 175.000 đồng chứ không phải trung bình giá trị giao dịch.”

**3. Trigger T1 (PDF).** Chọn **BTL2 lab**, mở [05_trigger_t1.sql](../../database/demo/05_trigger_t1.sql). Khi hai mã thử đều chưa tồn tại, chọn từ START TRANSACTION đến hết SELECT sau ROLLBACK rồi chạy **Run Selected Query một lần**. Mở các tab kết quả theo thứ tự. Nếu driver chỉ chạy được một câu mỗi lượt, dùng cách một phiên ở mục 4 của hướng dẫn chung, nhập mật khẩu lab.

Đọc số theo thứ tự: `BeforeInsert=0`; biên lai thử `BL_SQL_T1` được thêm với trạng thái `ChuaThanhToan`, tiền nhận/hoàn **0/0**; UPDATE thành **1/1**; sau DELETE, `AfterDelete=0`; `AfterRollback=0` cho phiên thử `P_SQL_T1`. File dùng giao dịch để dọn cả phiên và biên lai. Nếu chạy từng phần và dừng trước cuối, ROLLBACK trên đúng kết nối đó trước khi chuyển người.

Trong SQLTools **lab**, mở [05b_trigger_t1_sai.sql](../../database/demo/05b_trigger_t1_sai.sql). SELECT đầu phải thấy `BL_P12_01`, `DaThanhToan`, tiền nhận **15.000**, hoàn **0**. Bôi đen riêng UPDATE rồi riêng DELETE. Cả hai báo **60011** `IMMUTABLE_DOCUMENT`. Sau mỗi lần, chạy lại SELECT và đối chiếu trạng thái, tiền nhận và tiền hoàn. Mở [01_history.sql](../../database/08_triggers/01_history.sql), tìm `tr_bien_lai_tien_may_update` và `tr_bien_lai_tien_may_delete`.

> “T1 kiểm tra trạng thái cũ qua OLD ở BEFORE UPDATE/DELETE. Biên lai đã thanh toán phải giữ lịch sử, còn biên lai chưa thanh toán có thể điều chỉnh.”

**4. Hàm chi ví (PDF).** Với **runtime**, mở [08_ham.sql](../../database/demo/08_ham.sql) và chạy **hai SELECT đầu**. Giao dịch TK02 có nạp 50.000 đồng và trừ tiền máy 15.000 đồng. Với khoảng `[01/10, 01/11)`, hàm trả **15.000** cho TK02 và **NULL** cho `TK_NONE`. Chạy lại SELECT đọc giao dịch nếu muốn chứng minh việc gọi hàm không sửa ví.

> “Trong hàm, CURSOR duyệt giao dịch thành công trong khoảng nửa mở. Nạp tiền bị bỏ qua; trừ tiền máy/dịch vụ được cộng, hoàn tiền được trừ. Mã hội viên không tồn tại hoặc khoảng thời gian không hợp lệ trả NULL.”

**Bàn giao:** hai mã T1 thử đã mất sau rollback; `BL_P12_01` còn nguyên. Giữ seed biên lai cho phần doanh thu của Nguyễn Phúc Bảo Đạt. Hai ca đọc Q05 và hàm không cần dọn dữ liệu.

## D. Kịch bản nói và vấn đáp

- **6–7 phút:** 1 phút schema/FK, 1–2 phút Q05, 3 phút T1 đúng và bị chặn, 1 phút hàm chi ví.
- **3 phút:** Chạy T1 đúng, thử một UPDATE bị chặn và đọc lại biên lai; chạy hai SELECT đầu file `08`, rồi chỉ kết quả Q05 nếu được hỏi thêm.

| Câu hỏi | Trả lời |
|---|---|
| Tại sao tính AVG theo hội viên, không theo từng giao dịch? | Một người có thể giao dịch nhiều lần. Q05 dùng tập mã hội viên trong IN nên TK02 chỉ vào tập trung bình một lần. |
| Vì sao dùng OLD để chặn sửa biên lai? | Phải xét trạng thái trước thao tác. Dùng trạng thái mới có thể cho phép sửa lại trạng thái để vượt quy tắc bảo vệ. |
| Vì sao tiền nạp không tính vào chi ròng? | Nạp chỉ làm tăng số tiền có sẵn, chưa phải chi cho tiền giờ hay dịch vụ. |
| T1 và T2 khác nhau ra sao? | T1 bảo vệ lịch sử trên một bảng. T2 của Nguyễn Thành Đạt duy trì tổng qua hai bảng và dùng giá trị OLD/NEW theo từng loại thao tác. |
| Hỏi chéo với Nguyễn Phúc Bảo Đạt: khoản 15.000 có xuất hiện hai lần trong doanh thu ngày không? | Tiền trừ ví giải thích cách khách trả. Báo cáo doanh thu lấy 15.000 từ biên lai đã thanh toán, không cộng lại luồng trừ ví thành một nguồn thu thứ hai. |

Minh chứng đã lưu: [CLI trước/sau](../../evidence/dbms/vscode_20261121/demo_cli.txt) · [lỗi SQLTools](../../evidence/dbms/vscode_20261121/sqltools_errors.txt) · [test SQL](../../tests/sql/test_p12_database.py).

## Hình và trang PDF đã đối chiếu

Số trang in ở chân trang của PDF build ngày 29/11.

| Nội dung | Hình | Trang |
|---|---|---|
| Q05, hội viên và ví | 1.19 | 28 |
| T1 chặn sửa biên lai | 2.9 | 40 |
| T1 cho phép biên lai chưa thu | 2.10 | 41 |
| Hàm chi ví ròng | 2.21 | 54 |
| Dữ liệu nguồn Q05 | B.5 | 71 |

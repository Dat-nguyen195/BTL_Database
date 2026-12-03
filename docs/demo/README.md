# BTL2 L09 · Nhóm 09 — Tra cứu phân công và tệp demo

**Lần đầu mở dự án:** làm [mục 1–3 của hướng dẫn cài MySQL và SQLTools](Huong_dan_demo_MySQL_SQLTools.md) đến khi đăng nhập được cả runtime và lab, chạy trọn một giao dịch và đọc lại dữ liệu sau lỗi 60011. Sau đó mở tên mình trong bảng dưới. Mỗi hướng dẫn có bốn phần: nhiệm vụ, giải thích code, thao tác thực hành và vấn đáp. Dùng [runbook](runbook.md) khi cả nhóm tổng duyệt.

| Thành viên | MSSV | Mục phụ trách theo bảng kê | Demo chính | Hướng dẫn cá nhân |
|---|---|---|---|---|
| Nguyễn Minh Đạt | 2410694 | 1.1.a–b, 1.1.Demo · 1.2.a · 2.1.a–c, 2.1.Demo · YC 1 | Lược đồ, Q01, CRUD khu vực → **A** | [Các bước của Minh Đạt](Huong_dan_demo_Nguyen_Minh_Dat.md) |
| Nguyễn Thành Đạt | 2410709 | 2.2.b và Demo · 2.4.b và Demo · YC 2 · Thêm 1–4 | T2, hàm tổng đơn → **B** · kiểm thử ví, TikZ, bộ đo chỉ mục, Tailscale | [Các bước của Thành Đạt](Huong_dan_demo_Nguyen_Thanh_Dat.md) |
| Nguyễn Phúc Bảo Đạt | 2410696 | 1.1.c · 1.2.b–c · 2.3.a và Demo · YC 3 | Bốn chỉ mục vận hành, Q02–Q03, doanh thu ngày → **C** | [Các bước của Bảo Đạt](Huong_dan_demo_Nguyen_Phuc_Bao_Dat.md) |
| Nguyễn Hữu Tây | 2413095 | 1.1.a–b · 1.2.e · 2.2.a và Demo · 2.4.a và Demo | Khóa ngoại, Q05, bảo vệ biên lai, chi ví ròng | [Các bước của Hữu Tây](Huong_dan_demo_Nguyen_Huu_Tay.md) |
| Trần Tiến Thành | 2413181 | 1.1.c, 1.1.c Demo · 1.2.d · 2.3.b và Demo | Chỉ mục thực đơn, đo trước/sau, Q04, phân loại tồn kho | [Các bước của Tiến Thành](Huong_dan_demo_Tran_Tien_Thanh.md) |

Mỗi người **20%** theo [JSON phân công](../report/latex/team_assignments.json). Mã ở bảng trên theo **bảng kê**. Trong thân [PDF hiện hành](../report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf), chỉ mục nằm ở **§1.2**, năm truy vấn ở **§1.3**. Các số trang dưới đây là số in ở chân trang.

## Nguyễn Minh Đạt · 2410694

- **Phạm vi và mã nguồn.** 12 bảng trong [danh tính](../../database/01_schema/01_identity.sql) và [máy trạm](../../database/01_schema/02_workstations.sql), cùng PK/UNIQUE/CHECK. Trong [01_operations.sql](../../database/05_queries/01_operations.sql), phụ trách Q01. Màn hình **A – Quản lý khu vực** dùng [change_area](../../apps/backend/src/services/area_service.py) để gọi [sp_khu_vuc_insert, sp_khu_vuc_update, sp_khu_vuc_delete](../../database/06_procedures/04_khu_vuc_crud.sql).
- **Thứ tự mở.** [01_metadata](../../database/demo/01_metadata.sql) → [01b, câu CHECK](../../database/demo/01b_check_sai.sql) → Q01 → [04 CRUD](../../database/demo/04_khu_vuc.sql) và [04b ca sai](../../database/demo/04b_khu_vuc_sai.sql) → màn hình A và [09, khối A](../../database/demo/09_web_doi_chieu.sql). PDF và 59.
- **Kết quả và dọn.** Dùng **runtime** để đọc/CALL. Có 23 bảng, 36 CHECK. Q01 ở KV01 trả M01, M02, M04. Dùng **lab** thử đặt M01 thành `INVALID`, MySQL trả 3819. Muốn thấy **60009**, dừng file 04 ngay sau INSERT thành công rồi chạy câu INSERT trùng ở 04b. Quay lại 04 để sửa rồi xóa KVSQL09. Trên web xóa KVWEB09 và đọc lại bằng khối A.
- **Vấn đáp.** Vì sao Q01 hiển thị cả máy `ONLINE`? Thủ tục DELETE kiểm tra hai loại phụ thuộc nào trước khi cho xóa KV01?

## Nguyễn Thành Đạt · 2410709

- **Phạm vi và mã nguồn.** T2 gồm [ba AFTER trigger](../../database/08_triggers/03_order_detail_triggers.sql) trên chi tiết đơn, cập nhật tổng sau INSERT/UPDATE/DELETE. Trong [02_functions_p12.sql](../../database/07_functions/02_functions_p12.sql), phụ trách `fn_tong_tien_don`. Màn hình **B – Chi tiết đơn dịch vụ** đi qua [edit_line](../../apps/backend/src/services/order_service.py) và [sp_sua_chi_tiet_don](../../database/06_procedures/06_edit_order_lines.sql).
- **Thứ tự mở.** [06 T2](../../database/demo/06_trigger_t2.sql) → [06b ca sai](../../database/demo/06b_trigger_t2_sai.sql) → [08, hai SELECT cuối](../../database/demo/08_ham.sql) → màn hình B và [09, khối B](../../database/demo/09_web_doi_chieu.sql). PDF và 60.
- **Kết quả và dọn.** Chọn nguyên file 06 trong SQLTools **lab**, chạy một lượt trên cùng phiên. Tổng của DH_SQL_T2 đi từ 0 → 30.000 → 45.000 → 0 đồng, cuối file `ROLLBACK`. Sửa dòng của đơn đã tiếp nhận DH_P12_01 bị chặn **60011**. Với **runtime**, hàm vẫn trả **52.000**. Trên web dùng mã đơn mới thay cả hai chỗ trong khối B. Thêm/sửa/xóa DV02 cho tổng **15.000 → 39.000 → 27.000 → 15.000**. Đơn web đã lưu riêng; ghi lại mã và bấm **Đơn mới** cho lượt sau.
- **Phần thêm, PDF.** **1** mở [test_old_order_must_reserve_current_session_hour_fee](../../tests/integration/test_boundary_regressions.py): ví còn khả dụng 10.000 đồng, trả đơn 15.000 đồng bị từ chối HTTP 409. **2** mở [lưu đồ TikZ doanh thu](../report/latex/diagrams/revenue.tex), Hình 2.16 PDF. **3** mở [script đo năm chỉ mục](../../scripts/benchmark_five_indexes.py) và [kết quả](../../evidence/queries/five_index_benchmark_20261129.json): 10 lượt mỗi pha, 5/5 cặp khớp hash.
- **Vấn đáp.** Vì sao AFTER UPDATE phải trừ giá trị dòng cũ? Khi thử sửa đơn đã tiếp nhận, làm sao phân biệt lỗi từ service với lỗi từ [BEFORE trigger](../../database/08_triggers/01_history.sql)?

## Nguyễn Phúc Bảo Đạt · 2410696

- **Phạm vi và mã nguồn.** Trong [01_indexes.sql](../../database/03_indexes/01_indexes.sql), phụ trách `ix_don_thoi_diem`, `ix_bien_lai_thanh_toan`, `ix_vi_nguoi_thoi_diem` và `ix_ca_khoang`. Trong [01_operations.sql](../../database/05_queries/01_operations.sql), phụ trách Q02 và Q03. Màn hình **C – Doanh thu theo ngày** gọi [get_daily_revenue](../../apps/backend/src/repositories/report_repo.py), rồi [sp_bao_cao_doanh_thu_ngay](../../database/06_procedures/05_reports_p12.sql). Thủ tục tồn kho ở cùng tệp thuộc Tiến Thành.
- **Thứ tự mở.** [02 chỉ mục](../../database/demo/02_chi_muc.sql) → Q02–Q03 → [07, khối doanh thu](../../database/demo/07_bao_cao.sql) → [07b, hai CALL đầu](../../database/demo/07b_bao_cao_sai.sql) → màn hình C và [09, khối C](../../database/demo/09_web_doi_chieu.sql). PDF và 62.
- **Kết quả.** Dùng **runtime**. Q02 trả DV03 trước DV01. Với 20–22/10/2026, so năm cột ngày, thu máy, thu dịch vụ, hoàn dịch vụ và doanh thu ròng. Ba ngày có doanh thu ròng lần lượt **67.000, 50.000 và 0 đồng**. Khoảng 01–31/10 trả 31 ngày; 01/10–01/11 báo **60001**. Các bước này chỉ đọc.
- **Vấn đáp.** Q03 nhóm theo ngày đặt, còn C ghi nhận thu và hoàn theo những thời điểm nào? Vì sao báo cáo vẫn trả một dòng cho ngày 22/10?

## Nguyễn Hữu Tây · 2413095

- **Phạm vi và mã nguồn.** 11 bảng trong [dịch vụ](../../database/01_schema/03_services.sql), [kho](../../database/01_schema/04_inventory.sql), [ca trực và ví](../../database/01_schema/05_staff_wallet.sql), cùng [các khóa ngoại](../../database/02_constraints/01_constraints.sql). Phụ trách [Q05](../../database/05_queries/02_reports.sql), hai trigger T1 [tr_bien_lai_tien_may_update và tr_bien_lai_tien_may_delete](../../database/08_triggers/01_history.sql) và [fn_tong_chi_vi_rong](../../database/07_functions/02_functions_p12.sql).
- **Thứ tự mở.** [01b, câu FK](../../database/demo/01b_check_sai.sql) → [03, dữ liệu ví](../../database/demo/03_du_lieu_truy_van.sql) và Q05 → [05 T1](../../database/demo/05_trigger_t1.sql) → [05b ca sai](../../database/demo/05b_trigger_t1_sai.sql) → [08, hai SELECT đầu](../../database/demo/08_ham.sql). PDF và 72.
- **Kết quả và dọn.** Với **runtime**, Q05 trả TK09 vượt mức trung bình 175.000 đồng. Hàm chi ví cho TK02 trả 15.000 đồng trong khoảng từ 01/10 đến trước 01/11, còn TK_NONE trả NULL. Với **lab**, chọn nguyên file 05 trong SQLTools rồi chạy một lượt: biên lai thử BL_SQL_T1 sửa/xóa được, cuối file rollback cả phiên P_SQL_T1. Chạy riêng từng lệnh sửa/xóa BL_P12_01 đã thanh toán ở 05b, cả hai báo **60011**.
- **Vấn đáp.** Nếu TK02 có hai giao dịch thành công thì số dư của TK02 được tính mấy lần trong AVG của Q05? Trong T1, vì sao kiểm tra trạng thái `OLD`?

## Trần Tiến Thành · 2413181

- **Phạm vi và mã nguồn.** Phụ trách [ix_dich_vu_filter](../../database/03_indexes/01_indexes.sql) và trình bày phép đo trước/sau của mục 1.1.c Demo. Trong [02_reports.sql](../../database/05_queries/02_reports.sql), phụ trách Q04 khử trùng cặp nhân viên–ca. Trong [05_reports_p12.sql](../../database/06_procedures/05_reports_p12.sql), phụ trách `sp_bao_cao_ton_dich_vu` và nhánh phân loại sau mỗi FETCH.
- **Thứ tự mở.** [02, EXPLAIN thực đơn](../../database/demo/02_chi_muc.sql) → [bảng số đo](../../evidence/queries/five_index_benchmark_20261129.json) → Q04 → [07, hai câu cuối](../../database/demo/07_bao_cao.sql) → [07b, CALL cuối](../../database/demo/07b_bao_cao_sai.sql). PDF và 48.
- **Kết quả.** Dùng **runtime**. Bộ đo thực đơn trả cùng **250 dòng** trước/sau. Q04 tính TK03 **1 ca, 5 giờ** dù có hai phân công trong CA01. Với NDV02 và ngưỡng 10, DV04 còn 8 là `SapHet`, DV05 còn 0 là `HetHang`. Ngưỡng −1 báo **60001**. Các lệnh demo chỉ đọc.
- **Vấn đáp.** Vì sao chỉ sửa COUNT thành COUNT(DISTINCT) vẫn có thể làm tổng giờ bị nhân đôi? Thứ tự bốn cột của chỉ mục thực đơn phục vụ điều kiện bằng và khoảng giá ra sao?

## Điểm cần nhóm xác nhận

[Seed Phần 1–2](../../database/04_seed/03_p12_demo_seed.sql) ghi “BD phụ trách” trong chú thích; JSON chưa có dòng giao riêng việc duy trì seed. Các nhiệm vụ web trong JSON được giao theo màn hình. Nếu cần ghi tên người bảo trì toàn bộ [main.js](../../apps/frontend/src/main.js) hoặc các tệp backend dùng chung, nhóm cần xác nhận thêm.

## Chuẩn bị chung

Dùng cùng **bộ nguồn, seed và PDF** trên năm máy. Kiểm tra SQLTools và Flask cùng trỏ vào schema `quan_net_btl2_vscode`. Dùng **runtime** (`quan_net_vscode_app`) để đọc/gọi routine, **lab** (`quan_net_vscode_lab`) cho DML trực tiếp. Theo [hướng dẫn SQLTools](Huong_dan_demo_MySQL_SQLTools.md) để cài đặt và [runbook](runbook.md) để tổng duyệt A/B/C.

## Giao diện ngày 29/11

A tự tải danh sách, bấm mã khu để điền biểu mẫu. B tự mở đơn vừa tạo, chọn món có tên/giá và đọc lại MySQL sau mỗi lần sửa. C hiển thị bảng tiền theo ngày. Xem [bốn vai trò và A/B/C](../../evidence/app/p3_20261129/verification.json), [ảnh SQLTools](../../evidence/dbms/sqltools_20261129/README.md).

Số hình và trang mới được kiểm tra tại bảng cuối từng hướng dẫn cá nhân.

Hướng dẫn dùng chung [Oracle Cloud, SQLTools qua SSH và demo offline](Oracle_Cloud_va_offline.md) · [Đối chiếu dữ liệu BTL1/BTL2](../design/shared_demo.md).

[Kịch bản player1 đặt món và cashier1 tiếp nhận từ hàng chờ](Hang_cho_tiep_nhan.md) dùng hai phiên trình duyệt trên cùng MySQL.

[Bật máy chủ và kết nối qua Tailscale](Tailscale.md) để năm thành viên dùng chung Flask và MySQL từ mạng khác. [Hướng dẫn Quick Tunnel trước đây](Laptop_server_demo.md).

- **Thêm 4 · Nguyễn Thành Đạt (2410709).** Đối chiếu cùng mã đơn HTTPS, hàng chờ thu ngân local và MySQL. Dùng hai phiên trên laptop chủ. [Tailscale Serve](Tailscale.md) · [Ảnh và kết quả cùng mã đơn](../../evidence/final_verification/tailscale_20261203/order-O20536C921BD604D5CDF/)

# Kế hoạch hoàn thiện Bài tập lớn 2 Hệ Cơ sở dữ liệu

**Hệ thống quản lý quán Net · L09 · Nhóm 09 · Ngày rà soát 20/11/2026**

Chốt ba luồng ứng dụng theo đúng các đối tượng SQL chấm ở Phần 2, đồng thời sửa khả năng dựng báo cáo và hoàn thiện minh chứng Phần 1–2. Dự án đã có nền MySQL và hai phần SQL để kế thừa. Bản PDF và ZIP đang có vẫn thuộc phạm vi Phần 1–2.

## 1. Yêu cầu dùng để nghiệm thu

Nguồn chính là DOCX của giảng viên có tên kết thúc bằng `(P1-2-3) (Updated 10112026).docx`, nằm trong `docs/requirements/`, và thông báo LMS người dùng cung cấp. `docs/requirements/requirements.md` đang ghi lịch và phạm vi từ đề cũ, cần cập nhật. MySQL là một hệ quản trị được cho phép. Tiếp tục dùng MySQL 8.4.13/InnoDB theo cấu hình dự án.

| Mục | Tiêu chí nghiệm thu từ mẫu |
|---|---|
| 1.1 · 3,5 điểm | Tạo tất cả bảng theo ánh xạ và tối thiểu 10 CHECK trên toàn CSDL. Đưa DDL ở dạng văn bản và có ảnh DBMS minh họa bảng đã tạo, ràng buộc đã áp dụng. |
| 1.2 · 1,5 điểm | Nêu năm nhu cầu đánh chỉ mục, gắn chức năng và màn hình cụ thể, có CREATE INDEX, diễn giải và ảnh so sánh trước/sau. Kế hoạch này đo riêng từng nhu cầu để bao phủ toàn mục. |
| 1.3 · 5 điểm | Năm truy vấn độc lập trên các bảng chính khác nhau với dữ liệu và kết quả DBMS. Hai truy vấn có SELECT/FROM/WHERE/ORDER BY, hai truy vấn thêm GROUP BY và hàm tổng hợp, một truy vấn có hai truy vấn lồng và hàm tổng hợp. |
| 2.1 · 2 điểm | Ba thủ tục thêm, sửa, xóa trên cùng một bảng. Có điều kiện, xử lý lỗi, lưu đồ, input/output, SQL tạo và gọi, ca đúng/sai và bảng dữ liệu liên quan. |
| 2.2 · 3 điểm | Hai yêu cầu trigger, một trong phạm vi một bảng và một ảnh hưởng hơn một bảng. Có lưu đồ, các sự kiện DML thích hợp, ca đúng/sai và ảnh dữ liệu liên quan trước/sau. Quy tắc biểu diễn được bằng ràng buộc khai báo trong CREATE TABLE không được tính điểm trigger. |
| 2.3 và 2.4 · 2,5 điểm mỗi mục | Hai procedure và hai function xử lý dữ liệu từ bảng, mỗi routine có điều kiện và vòng lặp. Mỗi routine có lưu đồ, input/output, lệnh tạo/gọi, dữ liệu liên quan và kết quả hợp lệ/không hợp lệ. |
| 3 · Hiện thực ứng dụng | Màn hình A đọc CSDL và thêm/sửa/xóa qua ba thủ tục của 2.1. Màn hình B riêng đọc CSDL và thêm/sửa/xóa dữ liệu liên quan tới một nhóm trigger của 2.2. Màn hình C gọi routine đã trình bày ở Phần 2. Chọn procedure 2.3 để phù hợp cả cách ghi ở thân mẫu và bảng kê. Mục 3.1 trình bày công nghệ, cấu trúc nguồn, kiến trúc. Mục 3.2 trình bày từng màn hình và luồng FE–BE–DB. |
| Bảng kê, đánh giá và phụ lục | Mỗi dòng nhiệm vụ đánh dấu đúng một SV. Tỷ lệ đề xuất theo điểm phần việc, cả nhóm đồng thuận trước. Bảng đánh giá điền thông tin thành viên và tỷ lệ, để trống cột chấm. Gạch dưới người nộp. Đính kèm ERD cập nhật và bảng thay đổi cũ/mới/lý do. Có thể in ERD A3. |

**Điểm cần xác nhận với giảng viên.** Thân mẫu ghi Phần 3 là 10 điểm nhưng liệt kê 2,5 + 2,5 + 2 + 2 = 9. Bảng kê lại ghi 4 + 4 + 2 = 10 cho ba yêu cầu. Hoàn thành cả ba luồng và chuẩn bị hỏi đáp theo cả hai cách ghi. Khi điền điểm phân công, dùng cách quy đổi được lớp xác nhận.

**Lịch theo thông báo người dùng cung cấp.** LMS mở 00:00 ngày 01/12/2026 và đóng 23:59 ngày 07/12/2026, giờ Việt Nam. Nộp báo cáo giấy đủ ba phần ở buổi học thứ 5 tuần 49 theo lịch thực hành L09. Chốt ngày, tiết và phòng từ lịch lớp. Buổi báo cáo chính tuần 50. Thành viên hoặc nhóm vắng tuần 50 phải chủ động sắp xếp báo cáo tuần 49 và email giảng viên với cả nhóm cùng được biết. Mỗi máy thành viên cần có cùng nguồn, dữ liệu và báo cáo để tránh trừ 1 điểm teamwork. Thành viên cần giải thích được nội dung, code và lý do thiết kế để tránh bị 0 điểm theo thông báo.

## 2. Kết quả đối chiếu dự án hiện tại

| Hạng mục | Đã thấy trong dự án | Việc cần làm |
|---|---|---|
| 1.1 | 23 bảng kế thừa BTL1, đếm được 36 CHECK có tên từ DDL. Minh chứng cũ có danh sách bảng và một lỗi CHECK trên máy trạm, kèm một lỗi FK. | Xác nhận metadata trên bản MySQL dựng mới, minh họa các CHECK tiêu biểu trên nhiều bảng và ảnh toàn cửa sổ công cụ DBMS. |
| 1.2 | Năm câu CREATE INDEX phục vụ truy vấn và năm UNIQUE INDEX cho tính toàn vẹn. Chỉ `ix_dich_vu_filter` có benchmark. Kết quả cũ 267,313 → 68,820 ms trung bình, 20.000 dòng dữ liệu, 20 lượt, 949 dòng trả về, cả hai kế hoạch có Sort. | Đo bốn nhu cầu còn lại và cập nhật bảng năm nhu cầu theo câu SQL thực tế. |
| 1.3 | Q01 máy trạm, Q02 thực đơn, Q03 tổng hợp đơn, Q04 ca trực khử trùng nhân viên–ca, Q05 số dư so với AVG của nhóm có giao dịch hợp lệ với hai cấp lồng. Có test và dữ liệu P1–2. | Gắn từng Q với UC và tên màn hình cụ thể, ghi rõ màn hình có trong thiết kế BTL1 hay đã hiện thực, rồi lấy lại ảnh đầu vào và kết quả theo seed chốt. |
| 2.1 | `sp_khu_vuc_insert/update/delete` có SQL và ca đúng/sai. DELETE xét cả máy trạm và phân công trực. | Gọi đúng ba thủ tục từ màn hình quản lý khu vực. Bổ sung minh chứng xóa khu vực đang có phân công trực nếu bộ ảnh hiện tại chỉ cho thấy ca vướng máy trạm. |
| 2.2 | T1 bảo vệ biên lai đã thanh toán khi UPDATE/DELETE. T2 có ba AFTER trigger trên chi tiết, cập nhật tổng tiền đầu đơn, cùng ba BEFORE trigger bảo vệ trạng thái. | Ghi đủ BEFORE và AFTER có liên quan trong báo cáo. Minh họa hai bảng trước/sau cho cả ca thành công và ca bị chặn. Với T1, giải thích INSERT tạo lịch sử hợp lệ nên quy tắc bất biến được áp ở UPDATE/DELETE. |
| 2.3–2.4 | `sp_bao_cao_doanh_thu_ngay`, `sp_bao_cao_ton_dich_vu`, `fn_tong_chi_vi_rong`, `fn_tong_tien_don` đã dùng điều kiện và vòng lặp. | Làm rõ hợp đồng đầu vào, kết quả và cách báo lỗi. Hàm trả NULL ở ca không tồn tại, procedure có SIGNAL ở ca đầu vào sai. Đồng bộ lưu đồ và minh chứng. |
| 3 | Web Flask có phiên chơi, ví/đơn, kho/báo cáo. Luồng tạo đơn có kích hoạt INSERT trigger; API chưa cho sửa/xóa dòng đơn. Chưa có CRUD khu vực. Cả hai màn hình báo cáo doanh thu/tồn hiện đọc bằng SQL riêng trong `report_repo.py`. | Thực hiện A, B, C ở mục 3 của kế hoạch và thay chương ứng dụng cũ bằng Phần 3 theo mẫu. |
| Báo cáo và bàn giao | Hai PDF hiện có giống nhau theo SHA-256, 60 trang, bìa ghi Phần 1–2. ZIP bàn giao còn chứa DOCX cũ và không chứa PDF báo cáo. Build XeLaTeX hiện tại dừng ở `sql/demo_img_02_dbms_constraints.sql`, thư mục `generated/` cũng vắng. Generator hiện ghi đè `main.tex`, bìa và các chương đang chỉnh. | Sửa luồng dựng trước khi biên tập song song. Rebuild PDF và ZIP từ cùng bản nguồn có đủ dữ liệu, LaTeX, ảnh và ERD. |

Bộ test hiện thu thập được 96 ca. Kết quả lưu ngày 05/11 ghi 96 pass, 0 skip. Đây là kết quả của bản trước Phần 3. Lần rà soát này đã đọc code, seed, báo cáo, log cũ và thử biên dịch nguồn trên bản sao. Cấu hình thực thi hiện chặn kết nối Docker và socket MySQL nên bộ SQL/API/E2E chưa được chạy mới. Giữ hai loại bằng chứng này tách biệt trong báo cáo kiểm thử.

## 3. Ba màn hình cần hoàn thiện

| Màn hình | FE → BE → DB | Kịch bản nghiệm thu |
|---|---|---|
| **A. Quản lý khu vực** | Trang hoặc tab riêng cho Quản lý. Danh sách đọc từ `KHU_VUC`. Đề xuất GET/POST `/areas`, PATCH/DELETE `/areas/{ma}`. Ba thao tác ghi gọi đúng `CALL sp_khu_vuc_insert/update/delete` qua lớp repository/service và cập nhật danh sách từ DB. | Thêm KV99 → sửa tên và vị trí → xóa KV99. Thử thêm mã trùng, sửa/xóa mã không tồn tại, xóa khu có máy hoặc phân công trực. Hiển thị lỗi nghiệp vụ và đối chiếu dữ liệu sau lỗi. |
| **B. Chi tiết đơn dịch vụ chưa tiếp nhận** | Màn hình khác A. Đọc đầu đơn và các dòng từ DB. Đề xuất POST `/orders/{ma}/lines`, PATCH/DELETE `/orders/{ma}/lines/{ma_dich_vu}`. INSERT/UPDATE/DELETE thực sự xảy ra trên `CHI_TIET_GOI_DICH_VU`; trigger T2 cập nhật `DON_GOI_DICH_VU.TongTien`. Sau commit FE hiển thị tổng do DB trả. | Ví dụ bắt đầu 15.000đ, thêm một dòng chi tiết với số lượng 2, đơn giá 12.000đ → 39.000đ, sửa số lượng đó còn 1 → 27.000đ, xóa dòng vừa thêm → 15.000đ. Dùng một dòng khác giữ đơn vẫn có món, tiếp nhận rồi thử ghi lại: thao tác bị chặn và cả hai bảng giữ nguyên. |
| **C. Doanh thu theo ngày từ procedure** | Thêm lựa chọn hoặc màn hình gọi đúng `CALL sp_bao_cao_doanh_thu_ngay`; ưu tiên endpoint riêng để giữ hợp đồng báo cáo chi tiết hiện có. Giải mã result set JSON và hiển thị ngày, tiền giờ, tiền dịch vụ, tiền hoàn, doanh thu ròng. | Dùng seed ngày 20–22/10/2026 để đối chiếu giao diện với cùng câu CALL. Thêm ca ngày đảo, khoảng vượt giới hạn của procedure, ngày không phát sinh và kiểm tra quyền Quản lý. Chốt doanh thu theo ngày cho yêu cầu 3. Mẫu cho phép dùng chung màn hình với A hoặc B. |

Ở B, chọn quyền Quản lý/Thu ngân cho ca demo và chốt đầy đủ phạm vi quyền đối với các đối tượng hiện có. Chỉ cho chỉnh khi đầu đơn còn `MoiDat` và chưa thanh toán. Dùng lại thứ tự khóa hiện hữu của `order_service.lock_order`, thực hiện trong một giao dịch, lấy giá bán từ DB khi thêm món và giữ giá đã chụp khi đổi số lượng. Khi lỗi, rollback và hiển thị trạng thái đọc lại. Tài khoản runtime hiện có SELECT/EXECUTE và INSERT trên bảng chi tiết, do đó cần bổ sung cơ chế ghi phù hợp. Dùng quyền hẹp cho DML hoặc procedure bao thao tác. Trigger vẫn thực thi trên dòng chi tiết. Kiểm tra va chạm giữa sửa đơn và tiếp nhận, giá trị biên số lượng, thao tác lặp và quyền theo vai trò.

Một điểm hồi quy cần kiểm tra sớm ở B là `create_order` hiện dùng các dòng **đang lưu** để nhận diện yêu cầu tạo đơn gửi lại. Khi cho phép sửa dòng sau khi tạo, payload ban đầu có thể bị báo xung đột dù đúng mã yêu cầu. Chốt cách giữ dấu vết yêu cầu tạo ban đầu, hoặc chứng minh hợp đồng mới vẫn xử lý được retry sau sửa. Ưu tiên giữ hành vi cũ và bổ sung một ca hồi quy cụ thể. Đơn cũ đã có trước thay đổi cũng cần còn đọc và thao tác được theo trạng thái.

## 4. Kế hoạch Phần 1 và Phần 2

### Phần 1

1. Trên database sạch, đếm các bảng và CHECK có hiệu lực từ `information_schema`; lưu DDL ở dạng văn bản và chụp cửa sổ đầy đủ của MySQL CLI hoặc công cụ quản trị nhóm dùng. Chọn các ca miền giá/số lượng, thứ tự thời gian hoặc trạng thái; lưu lỗi và dữ liệu trước/sau.
2. Chạy từng phép đo trên dữ liệu đủ lớn và có độ chọn lọc hợp lý, giữ cùng câu truy vấn và cùng kết quả giữa hai giai đoạn. Với mỗi chỉ mục, ghi cột, query, màn hình, số dòng, số lượt, `EXPLAIN ANALYZE`, lượt đọc hoặc plan, thời gian và ảnh trước/sau. Dùng kết quả optimizer quan sát được để điều chỉnh truy vấn hoặc chỉ mục nếu cần.
3. Chốt bộ query demo và một bộ seed tái lập. Ghi rõ Q03 nhóm theo ngày đặt, báo cáo doanh thu nhóm theo ngày thanh toán/hoàn tiền. Q04 chứng minh khử trùng số ca khi cùng người trực nhiều khu. Q05 mô tả đúng nhóm dùng để tính trung bình và tập ứng viên được lọc. Chụp bảng nguồn và kết quả cho mỗi truy vấn.

| Chỉ mục hiện có | Câu truy vấn hoặc màn hình dùng để đo |
|---|---|
| `ix_dich_vu_filter` | Q-P12-02 · Lọc thực đơn theo nhóm, trạng thái và khoảng giá. |
| `ix_don_thoi_diem` | Q-P12-03 · Thống kê đơn đã thanh toán theo khoảng thời điểm đặt. |
| `ix_bien_lai_thanh_toan` | Doanh thu tiền giờ · Lọc biên lai theo khoảng thời gian thanh toán với điều kiện khoảng trên cột gốc. Nếu dùng trong procedure, cân nhắc đổi `DATE(cột)=ngày` sang khoảng nửa mở và xác nhận kết quả tương đương. |
| `ix_vi_nguoi_thoi_diem` | Lịch sử ví hội viên · Theo mã người chơi và khoảng thời gian giao dịch. |
| `ix_ca_khoang` | Lịch ca · Chọn phạm vi thời gian có độ chọn lọc hợp lý và đối chiếu điều kiện bắt đầu/kết thúc. |

### Phần 2

1. Bổ sung ma trận ca đúng/sai cho từng thao tác. Giữ lệnh tạo/gọi ở dạng có thể sao chép. Bên cạnh ảnh thực thi, đưa dữ liệu mẫu cần giải thích và mô tả dự kiến/thực tế, gồm mã lỗi hoặc NULL theo hợp đồng.
2. Với T2, chọn đầu đơn chưa tiếp nhận và một đầu đơn đã chốt. Sau mỗi INSERT/UPDATE/DELETE, chụp cặp đầu đơn–chi tiết tương ứng, chứng minh công thức cộng phần mới, cộng chênh lệch và trừ phần cũ. Ở ca bị chặn, chụp trước/sau cho cả hai bảng. Với T1, kiểm chứng biên lai chưa thanh toán thực hiện được thao tác hợp lệ và biên lai đã thanh toán bị từ chối UPDATE/DELETE.
3. Với hai procedure báo cáo, demo ngày có thu/hoàn và ngày có tổng bằng 0, cùng ba mức tồn hết/sắp hết/đủ. Với hai function, kiểm tra giá trị chuẩn và đối tượng không tồn tại. Duy trì ca biên tên dịch vụ dài và tổng tiền lớn đã có trong test.
4. Trong báo cáo nộp, ảnh cần có ít nhất một ảnh bao quát đầy đủ cửa sổ công cụ DBMS đang dùng cho nội dung liên quan theo lưu ý của mẫu, có chú thích và diễn giải. Ảnh client web nội bộ và log JSON hiện hành có thể dùng đối chiếu bổ sung.

## 5. Báo cáo, kiểm thử và đóng gói

- Sửa build trên bản sao trước khi biên tập. Tạo hoặc đưa vào source các tệp SQL và fragment mà `01_schema.tex` đang gọi, bổ sung nhãn và tham chiếu thực tế, chạy build sạch đến 0 lỗi/tham chiếu hỏng. Chỉnh `scripts/build_latex_report.py` để cập nhật phần dẫn xuất từ SQL và minh chứng mà giữ được phần biên tập của nhóm.
- Cập nhật bìa đủ Phần 1–2–3, học kỳ, lớp, nhóm, lịch thực hành, chủ đề và dấu gạch dưới người nộp. Đưa Phần 3 chính thức vào mục lục. Phần 3.2 có mỗi màn hình một mô tả chức năng, ảnh trước/sau và sequence hoặc flowchart FE–BE–DB chỉ rõ đối tượng SQL thực thi. Kiểm chứng mở phiên, ví, kho có thể đặt ở Phần 4 nếu nhóm đưa vào để chấm thêm.
- Đối chiếu bảng thay đổi với DDL, đặc biệt `ix_dich_vu_filter` thực tế là `(MaNhomDV, TrangThaiKinhDoanh, GiaBanHienHanh, MaDichVu)`. Dùng cùng một bản ERD chỉnh sửa/xuất PDF, đọc thử bản A3. Chốt bảng kê đủ ba yêu cầu Phần 3, mỗi dòng một người, tỷ lệ cả nhóm xác nhận. Sửa các số liệu cũ như “79 ca” theo kết quả lần chạy cuối.
- Chạy lại SQL/API/integration/Chrome trên MySQL 8.4.13 và trên một bản giải nén sạch. Các ca bổ sung cần chứng minh A gọi đủ ba thủ tục, B thực hiện cả ba DML và giữ tổng khớp sau lỗi, C lấy dữ liệu từ đúng procedure. Chạy lại toàn bộ test vốn có và lưu log/JUnit cùng mã commit. Nhật ký ghi rõ ca nào pass/skip khi báo cáo kết quả.
- Dựng PDF P1–2–3 và ZIP demo từ một commit/tag chốt. Cập nhật README, tên đầu ra của script, runbook, manifest và SHA-256. Cả năm máy cài sẵn DB, bảng, seed, trigger, procedure và function. Giải nén thử trên máy khác và chạy đủ A/B/C từ dữ liệu chốt; tải sẵn phụ thuộc để có thể demo khi mất mạng. Chuẩn bị một bộ lệnh SQL ngắn và seed demo để khôi phục trên database riêng.
- Kiểm tra PDF in từ đúng tệp sẽ nộp, đủ bảng kê, đánh giá, ảnh và phụ lục. Tải bản báo cáo lên đúng mục LMS trong cửa sổ nộp và xác nhận tệp mở được. ZIP đồng nhất dùng để bàn giao cho các thành viên, theo định dạng LMS nếu mục nộp yêu cầu thêm.

## 6. Thứ tự thực hiện và lịch nội bộ đề xuất

| Thời gian | Sản phẩm phải xong |
|---|---|
| **20–22/11** | Chốt ba màn hình, trách nhiệm từng dòng, ca demo, mẫu chuẩn và lịch lớp. Sửa build báo cáo sạch. Xác nhận môi trường MySQL dùng chung. |
| **23–25/11** | Hoàn thiện A/B/C qua FE–BE–MySQL. Chạy ca đúng/sai và hồi quy. Song song hoàn tất năm phép đo chỉ mục và bộ screenshot SQL. |
| **26–29/11** | Hoàn chỉnh 3.1/3.2, rà cả ba phần theo DOCX, đồng bộ ERD và bảng kê. Chạy full suite và thử gói trên máy thứ hai. |
| **30/11–01/12** | Dựng một ứng viên nộp đủ ba phần. 5/5 thành viên chạy cùng gói, tổng duyệt hỏi chéo. In theo lịch lớp và có thể nộp LMS từ 01/12. |
| **Tuần 49, theo lịch L09** | Mang bản in đủ ba phần. Xử lý báo cáo sớm nếu có người vắng tuần 50 theo thông báo. |
| **06/12 nội bộ · 07/12 23:59 hạn chính thức** | Chốt tệp và kiểm tra biên nhận LMS. Tổng duyệt lại trên bộ nguồn và dữ liệu dùng cho tuần 50. |

Mỗi thành viên thực hành một lần đổi vai: thao tác trên web, chỉ đúng route/service/SQL tương ứng, giải thích trạng thái trước/sau và trả lời một câu ngoài phần phụ trách. Câu nên luyện gồm vì sao T1 cần OLD và CHECK chưa đủ, vì sao T2 cần cả ba sự kiện và không cộng tổng ở FE, khi nào khu vực bị FK chặn, chỉ mục ghép có thể vẫn cần Sort vì sao, đâu là khác biệt ngày đặt và ngày thu, và hệ thống làm gì khi gửi lại hoặc khi hai thao tác cùng sửa một đơn.

**Điều kiện chốt bản nộp.** Cả ba màn hình chứng minh được kết nối với các đối tượng SQL đã nêu trong báo cáo. Mỗi mục bắt buộc có văn bản SQL và minh chứng DBMS phù hợp. PDF và gói nguồn tái tạo được từ bản sạch. Việc xác nhận trên cả năm máy và diễn tập hỏi đáp do từng thành viên thực hiện trước buổi bảo vệ.

## 7. Điều chỉnh sau rà soát cuối và prompt thực hiện

**Thứ tự ưu tiên.** Kiểm tra ngay khả năng kết nối DB bằng tài khoản runtime, kết nối thử nghiệm bằng tài khoản được cấp quyền, trình duyệt, và build XeLaTeX trên bản sao. Sau đó mới tạo số liệu hay ảnh theo môi trường đã xác nhận. Nếu một phụ thuộc bị chặn, tiếp tục phần độc lập. Ghi điều kiện chạy lại khi bàn giao.

**Dữ liệu trên máy đã cài.** `scripts/start_backend_demo.py` chỉ gọi initialize và tạo quyền runtime khi database chưa tồn tại. Nếu thay đổi routine, schema hoặc quyền, cung cấp đường nâng cấp có thể chạy lại an toàn. Trên một bản sao có dữ liệu, chạy nâng cấp hai lần rồi thử A/B/C bằng tài khoản ứng dụng. Kiểm tra dữ liệu cũ, quyền và kết quả gọi routine. Không chạy thử migration trên CSDL demo chính.

**Hai ca biên phải chốt.** Với đơn nháp, thêm/sửa/xóa thay đổi các dòng hiện tại, trong khi logic nhận diện gửi lại đang so với các dòng này. Tách dấu vết yêu cầu tạo ban đầu khi cần, kiểm tra gửi lại cả cùng và khác payload. Với đơn cũ thiếu dấu vết, mô tả và kiểm thử hành vi thực tế. Với doanh thu, SQL đang kiểm tra `DATEDIFF > 31` nhưng vòng lặp tính cả hai đầu. Nếu giữ hợp đồng tối đa 31 ngày lịch như thông báo lỗi, kiểm tra từ 01/10 đến 31/10 hợp lệ và 01/10 đến 01/11 bị từ chối. Ghi đây là điều chỉnh hợp đồng nội bộ của ứng dụng, không phải quy định của giảng viên.

**Bằng chứng chấm và xác nhận của nhóm.** Mỗi mục cần dẫn tới trang hoặc hình cụ thể của PDF cuối. Tách những việc Codex kiểm tra được trên máy hiện tại khỏi xác nhận chạy đủ năm máy, hỏi đáp, đồng thuận tỷ lệ, in và nộp LMS. Trong kết quả bàn giao ghi trạng thái có thật của từng việc. Hai màn hình A và B phải phân biệt khi điều hướng và khi chụp ảnh. C có thể là một chế độ của màn hình báo cáo hiện có.

### Prompt cuối để giao Codex

```text
Hãy thực hiện toàn bộ kế hoạch trong Ke_hoach_BTL2_CSDL_Nhom09.md cho repo BTL2_Database_HK261. Đọc toàn bộ file này, nhất là điều chỉnh ở mục 7, và mẫu DOCX P1-2-3 Updated 10112026 trong docs/requirements/. DOCX là căn cứ chấm. Kiểm tra lại working tree và bảo toàn nội dung nhóm đang sửa. Mục tiêu là bàn giao ứng dụng, SQL, seed, minh chứng, PDF đủ ba phần và ZIP chạy được.

0. Rà soát toàn bộ dự án hiện tại trước khi chỉnh sửa.

- Xác định đúng gốc repo, đọc AGENTS.md áp dụng, xem git status, git diff, các thay đổi đã stage và các tệp mới liên quan. Nhận diện phần nhóm đang làm dở để tích hợp đúng phiên bản.
- Đọc đề, mẫu DOCX cập nhật, ánh xạ từ BTL1, quy tắc nghiệp vụ và runbook. Dùng cây thư mục để tìm mã nguồn SQL, backend, frontend, test, minh chứng và nguồn báo cáo. Đối chiếu README với cấu hình và các script thật để biết dự án khởi động thế nào, seed được nạp lúc nào, quyền nào được cấp và PDF/ZIP được sinh từ đâu.
- Lần theo từng luồng A/B/C từ thao tác giao diện qua request, route Flask, service/repository đến câu SQL hoặc CALL thực thi. Với luồng chưa hoàn chỉnh, chỉ rõ đã có đến tầng nào. Ghi tên file và hàm, procedure, trigger hoặc bảng cụ thể. Kiểm tra thêm các luồng đang dùng chung code, đặc biệt tạo/tiếp nhận/thanh toán đơn, chống gửi lặp, phân quyền và báo cáo doanh thu hiện tại.
- Chạy các kiểm tra ban đầu khả thi trên môi trường thử nghiệm trước khi sửa. Đọc test và minh chứng sẵn có, ghi rõ kết quả nào được chạy lại trên phiên bản hiện tại và kết quả nào đến từ lần chạy trước. Khi môi trường chặn một phép thử, ghi rõ bước bị chặn và tiếp tục rà soát các phần còn lại.
- Trước bản sửa đầu tiên, gửi một cập nhật ngắn trong cuộc trò chuyện gồm sơ đồ luồng bằng chữ và bảng đối chiếu “Yêu cầu | Hiện trạng và bằng chứng file/hàm/test | Khoảng thiếu | Hành động”. Bao phủ các mục 1.1–1.3, 2.1–2.4, ba yêu cầu ứng dụng và quy trình dựng báo cáo. Nếu repo đã khác kế hoạch, nêu phát hiện và điều chỉnh đầu việc theo mẫu chấm. Sau cập nhật, tiếp tục triển khai ngay các bước còn cần thiết.

1. Thử kết nối MySQL, chạy kiểm tra bằng tài khoản app, kiểm tra Chrome và build XeLaTeX trên bản sao. Sửa nguồn hoặc generator để tái tạo đủ file SQL, bảng, hình và tham chiếu, đồng thời giữ được nội dung biên tập của nhóm.
2. Hoàn thiện hai màn hình riêng cho CRUD KHU_VUC qua đúng ba procedure 2.1 và chỉnh dòng đơn dịch vụ qua đủ INSERT/UPDATE/DELETE kích hoạt trigger T2. Gắn báo cáo doanh thu với CALL sp_bao_cao_doanh_thu_ngay của 2.3. Dùng tài khoản runtime thật, giữ quyền theo vai trò, kiểm tra transaction, rollback, retry sau sửa đơn và cạnh tranh với tiếp nhận đơn. Chốt và kiểm thử giới hạn ngày theo mục 7.
3. Nếu thay đổi schema, routine hoặc quyền, kiểm tra cả cài mới và nâng cấp trên bản sao dữ liệu cũ. Chạy nâng cấp lần hai để kiểm tra khả năng lặp lại. Đối chiếu dữ liệu cũ trước/sau.
4. Hoàn tất mục 1.1–1.3 và 2.1–2.4 theo kế hoạch. Đo thực tế năm nhu cầu chỉ mục. Lưu ảnh toàn cửa sổ công cụ DBMS, SQL dạng văn bản, kết quả đúng/sai, trước/sau và giải thích. Với A/B/C, kiểm tra từ trình duyệt qua backend tới MySQL. Với B, đọc lại cả đầu đơn và dòng chi tiết sau mỗi thao tác. Với C, so sánh từng ngày và từng cột với cùng câu CALL trong DBMS.
5. Hoàn thiện 3.1 và 3.2, ERD, bảng thay đổi, phụ lục, bảng kê và đánh giá. Dựng PDF và ZIP từ cùng bản nguồn. Mở PDF kiểm tra ảnh, SQL, lưu đồ và tham chiếu. Giải nén ZIP sang thư mục mới rồi chạy theo runbook. Chạy lại bộ test cũ và các ca hồi quy mới. Chỉ ghi PASS, số đo và ảnh đã thực sự thu được.
6. Bàn giao đường dẫn PDF, ZIP, hướng dẫn demo, kết quả test kèm phiên bản MySQL, và bảng nghiệm thu từng yêu cầu dẫn đến trang/hình trong PDF cùng file chứng cứ. Nêu rõ phần còn bị chặn, các xác nhận cần thành viên thực hiện và nguyên nhân cụ thể. Không tự suy ra điểm, tỷ lệ đóng góp hay kết quả chạy trên máy chưa kiểm tra.

Trực tiếp sửa và kiểm thử đến khi hoàn thành các bước khả thi. Phạm vi bàn giao là bản local. Giữ nguyên database demo chính khi thử cài mới, nâng cấp và benchmark. Phần gửi email, push, in và nộp LMS do tôi thực hiện.
```


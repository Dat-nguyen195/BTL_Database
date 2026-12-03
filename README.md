# BTL2 · Hệ thống quản lý quán Net

Hệ Cơ sở dữ liệu (CO2013), HK261 · L09 · Nhóm 09

**GVHD: ThS. Trần Thị Quế Nguyệt**

Dự án kế thừa mô hình BTL1 để quản lý máy trạm, phiên chơi, ví, đơn dịch vụ, kho và báo cáo. Cơ sở dữ liệu dùng MySQL 8.4.13 / InnoDB. Ứng dụng dùng Python 3.12 / Flask 3.1.3 và HTML, CSS, JavaScript.

Phần 1 gồm lược đồ 23 bảng, ràng buộc, chỉ mục, seed và năm truy vấn. Phần 2 gồm ba thủ tục CRUD khu vực, hai nhóm trigger, hai thủ tục báo cáo và hai hàm. Phần 3 đưa các luồng A/B/C lên web. Backend xử lý xác thực phiên, CSRF, quyền theo vai trò, khóa giao dịch và chống gửi lặp.

[Báo cáo PDF Phần 1–2–3](docs/report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf) · [Yêu cầu bài tập](docs/requirements/requirements.md) · [Bảng nghiệm thu và minh chứng](docs/demo/nghiem_thu_local.md)

## Tìm nhanh trong dự án

| Việc cần làm | Mở từ thư mục chứa README này |
|---|---|
| Cài MySQL và chạy demo SQL | [Bộ cài gồm schema, routine và seed](scripts/run.sql) · [SQL theo từng mục demo](database/demo/) |
| Cấu hình triển khai | [Docker Compose và cấu hình máy chủ](infrastructure/README.md) |
| Chạy web trong VS Code | [Hướng dẫn cấu hình và chạy](docs/demo/Huong_dan_demo_MySQL_SQLTools.md) · [Điểm khởi động Flask](apps/backend/run.py) · [Mã giao diện](apps/frontend/) |
| Dùng laptop của Đạt làm máy chủ cho cả nhóm | [Cài đặt và bật demo qua Tailscale](docs/demo/Tailscale.md) |
| Tập trình bày | [Kịch bản A/B/C](docs/demo/runbook.md) · [Hướng dẫn của năm thành viên](docs/demo/) |
| Xem hoặc sửa báo cáo | [PDF định in](docs/report/latex/BTL2_L09_Nhom09_P1_P2_P3.pdf) · [Mở main.tex trong VS Code](docs/report/latex/main.tex) |
| Tìm kết quả kiểm tra | [Mục lục minh chứng](evidence/README.md) · [Cách chạy lại test](tests/README.md) |
| Lấy gói bàn giao từ repo | Trong repo, mở `dist/` để lấy PDF định in, ZIP bàn giao, ZIP nguồn LaTeX và `SHA256SUMS`. Khi đọc từ ZIP đã giải nén, mở PDF theo liên kết ở hàng trên. |

## Bắt đầu từ ZIP hoặc bản sao repo

1. Giải nén ZIP bàn giao. Trong VS Code chọn **File → Open Folder…** và mở thư mục trực tiếp chứa README này, `apps/`, `database/` và `scripts/`.
2. Chuẩn bị MySQL local hoặc Docker và kết nối SQLTools theo [hướng dẫn cài đặt chung, mục 1–3](docs/demo/Huong_dan_demo_MySQL_SQLTools.md). Cài sẵn bảng, seed, trigger, procedure và function **trước buổi học**. Bộ cài SQL là [scripts/run.sql](scripts/run.sql). Mặc định bộ cài tạo schema luyện tập `quan_net_btl2_vscode`. Tạo tài khoản riêng cho schema này bằng [script cấp quyền](database/00_bootstrap/01_vscode_accounts.sql).
3. Tạo hai kết nối SQLTools cùng host, cổng và schema. Dùng **runtime** (`quan_net_vscode_app`) để SELECT, CALL và làm tài khoản MySQL của web. Dùng **lab** (`quan_net_vscode_lab`) cho các bài thực hành DML trực tiếp. Cổng mẫu là `13317` khi dựng container mới theo hướng dẫn, `13307` thường dùng cho container demo cũ và `3306` cho MySQL cài trực tiếp. Dùng cổng thực tế của máy.
4. Mở [01_metadata.sql](database/demo/01_metadata.sql), chạy câu đầu để kiểm tra MySQL, schema và user. Kiểm đếm **23 bảng, 36 CHECK**. Ca trình diễn cần seed đúng. Ví dụ, `DH_P12_01` phải có tổng 52.000 đồng và biên lai `BL_P12_01` đã thanh toán. Nếu số liệu lệch, đối chiếu với mục chuẩn bị trong hướng dẫn cá nhân.

Nếu kết nối, quyền hoặc dữ liệu chưa đúng, xem [mục xử lý lỗi của hướng dẫn chung](docs/demo/Huong_dan_demo_MySQL_SQLTools.md#6-xử-lý-lỗi-và-tổng-duyệt). Giữ `.env` và mật khẩu trên máy. Gói bàn giao mang `.env.example` để mỗi người tự cấu hình.

## Hai lối vào demo

- **Phần 1–2, SQL trực tiếp.** Mở [các script theo rubric](database/demo/) cho lược đồ, ràng buộc, chỉ mục, thủ tục, trigger và hàm. Năm truy vấn nằm trong [database/05_queries](database/05_queries/). Chọn câu trong SQLTools và chạy **Run Selected Query** (Ctrl+E, Ctrl+E). Với ca T1/T2 đúng, chạy nguyên giao dịch theo [bài thực hành SQLTools](docs/demo/Huong_dan_demo_MySQL_SQLTools.md#3-kết-nối-sqltools-và-kiểm-tra). Bộ cài có `DELIMITER` dùng mysql CLI trong terminal VS Code. Phần SQL thủ công không cần Python.
- **Phần 3, web và SQLTools.** Tạo venv, cài [requirements.lock](apps/backend/requirements.lock), sao chép `.env.example` thành `.env` nếu chưa có và điền cấu hình runtime của schema luyện tập. Chọn interpreter trong VS Code, sau đó vào **Run and Debug → BTL2: Chạy web (schema đã cài)** và nhấn **F5**. Mở **http://127.0.0.1:5000** hoặc cổng đã cấu hình. Đăng nhập web bằng tài khoản seed `admin` / `MatKhau123!`. Trình bày **A – Quản lý khu vực**, **B – Chi tiết đơn dịch vụ**, **C – Doanh thu theo ngày (thủ tục)** và đọc lại dữ liệu bằng [09_web_doi_chieu.sql](database/demo/09_web_doi_chieu.sql). Xem [các bước và số liệu mong đợi](docs/demo/runbook.md#khi-trình-bày).

Nếu chỉ muốn thử web với Docker bằng quy trình khởi động nhanh cũ, dùng [lối khởi động bằng script trong runbook](docs/demo/runbook.md#lối-khởi-động-nhanh-có-sẵn). Script `start_backend_demo.py` có thể tự dựng MySQL ở cổng 13307, tạo schema `quan_net_btl2` và nạp seed lần đầu. Luồng SQLTools của buổi demo dùng schema luyện tập nêu trên.

## Chọn hướng dẫn theo MSSV

| Họ và tên | MSSV | Nội dung chính | Hướng dẫn |
|---|---|---|---|
| Nguyễn Thành Đạt | 2410709 | T2, hàm tổng đơn, kiểm thử giao dịch, lưu đồ TikZ và bộ đo chỉ mục | [Demo Nguyễn Thành Đạt](docs/demo/Huong_dan_demo_Nguyen_Thanh_Dat.md) |
| Nguyễn Minh Đạt | 2410694 | Danh tính và máy trạm, PK/UNIQUE/CHECK, Q01, CRUD khu vực | [Demo Nguyễn Minh Đạt](docs/demo/Huong_dan_demo_Nguyen_Minh_Dat.md) |
| Nguyễn Phúc Bảo Đạt | 2410696 | Chỉ mục vận hành, Q02–Q03, doanh thu ngày | [Demo Nguyễn Phúc Bảo Đạt](docs/demo/Huong_dan_demo_Nguyen_Phuc_Bao_Dat.md) |
| Nguyễn Hữu Tây | 2413095 | Dịch vụ, kho, ca, ví và FK, Q05, T1, hàm chi ví ròng | [Demo Nguyễn Hữu Tây](docs/demo/Huong_dan_demo_Nguyen_Huu_Tay.md) |
| Trần Tiến Thành | 2413181 | Chỉ mục thực đơn và đo trước/sau, Q04, báo cáo tồn kho | [Demo Trần Tiến Thành](docs/demo/Huong_dan_demo_Tran_Tien_Thanh.md) |

Nguồn phân công là [team_assignments.json](docs/report/latex/team_assignments.json), trình bày trong Phụ lục E của PDF. Tỷ lệ đóng góp là **20% mỗi người**. Phần 3 giao màn hình A cho Nguyễn Minh Đạt, B cho Nguyễn Thành Đạt và C cho Nguyễn Phúc Bảo Đạt.

## Kiểm thử và đóng gói

- Xem [hướng dẫn kiểm thử](tests/README.md) để chạy pytest trên MySQL thử nghiệm. Tài khoản test cần quyền tạo/xóa database và user tạm. Ca trình duyệt cần Chrome hoặc Chromium. [Minh chứng](evidence/README.md) liệt kê log SQL, benchmark, ảnh web và JUnit đã lưu. [Bảng nghiệm thu](docs/demo/nghiem_thu_local.md) nối từng yêu cầu với script và trang PDF.
- Nguồn web ở [apps/backend](apps/backend/) và [apps/frontend](apps/frontend/). Thiết kế và giao dịch ở [docs/design](docs/design/). Ứng dụng chưa điều khiển máy vật lý và chưa có API hủy/hoàn đầy đủ.
- Cần TeX Live, XeLaTeX và latexmk để dựng PDF. Sửa nội dung ở [nguồn LaTeX](docs/report/latex/main.tex) và các tệp section. Xem [README LaTeX](docs/report/latex/README.md) và [các công cụ dựng](scripts/README.md).

```bash
./scripts/build_report_latex.sh --refresh-sources
apps/backend/.venv/bin/python scripts/package_deliverables.py
```

Có thể sao chép nguyên thư mục `dist/` sang máy khác và kiểm tra cả PDF lẫn hai ZIP bằng `(cd dist && sha256sum -c SHA256SUMS)`. ZIP bàn giao kèm cấu hình chạy web và hai kết nối SQLTools mẫu hỏi mật khẩu. Cấu hình kết nối cá nhân, `.env` và tệp `.session.sql` chỉ lưu trên máy.

## Web dùng chung và demo offline

Cài mới từ `scripts/run.sql`. Với schema đã có P3, áp dụng `database/migrations/02_members.sql` trước khi bật web. Luồng hội viên, vãng lai và giỏ nhiều món được mô tả trong [đối chiếu dữ liệu](docs/design/shared_demo.md). Hướng dẫn OCI Always Free, SQLTools qua SSH và hai lệnh xuất/khôi phục có ở [Oracle Cloud và demo offline](docs/demo/Oracle_Cloud_va_offline.md).

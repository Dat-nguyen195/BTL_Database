# Công cụ dự án

Chạy từ gốc dự án. Các công cụ kết nối MySQL dùng Python trong `apps/backend/.venv`; cài thư viện từ `apps/backend/requirements-dev.lock` khi cần Playwright.

| Công cụ | Mục đích |
|---|---|
| `start_backend_demo.py` | Sinh cấu hình local, khởi động MySQL, cài database mới và chạy Flask/worker |
| `bootstrap_backend.py` | Cài schema/routine/seed và tài khoản hạn quyền; từ chối ghi đè database hiện có |
| `seed_demo_p12.py` | Nạp seed P1–2, không ghi đè bộ dữ liệu đã có hoặc chưa đầy đủ |
| `check_backend.py` | Đọc phiên bản, số bảng/routine, múi giờ và danh tính runtime |
| `submission_queries.py` | Đọc năm truy vấn báo cáo từ SQL chính thức |
| `benchmark_index.py` | Đo Q-P12-02 trên database tạm; lưu kế hoạch và số đo JSON |
| `capture_dbms_evidence.py` | Chạy 28 minh chứng SQL thật, lưu SQL/JSON, ảnh PNG và PDF giữ văn bản |
| `export_eer_vectors.py` | Xuất SVG đã kèm trong bộ nguồn thành PDF vector, không cần thư mục BTL1 bên ngoài |
| `build_latex_report.py` | Đồng bộ SQL, hình và bảng dẫn xuất cho báo cáo; giữ nguyên nội dung biên tập |
| `build_report_latex.sh` | Biên dịch XeLaTeX, dùng cùng một kết quả cho PDF xem trong VS Code và PDF bàn giao |
| `package_deliverables.py` | Chép PDF định in, tạo ZIP LaTeX, ZIP bàn giao và SHA256SUMS trong `dist/`; quét bí mật, kiểm tra CRC/hash |

```bash
# Tạo lại minh chứng: cần MySQL và Chrome/Chromium
apps/backend/.venv/bin/python scripts/capture_dbms_evidence.py

# Cập nhật dữ liệu dẫn xuất rồi biên dịch
./scripts/build_report_latex.sh --refresh-sources

# Đóng gói bộ hiện tại
apps/backend/.venv/bin/python scripts/package_deliverables.py
```

Lượt chạy minh chứng/benchmark tạo database tạm và chỉ dọn database do chính lượt đó tạo. Cấu hình kết nối được đọc từ `.env` riêng; không đưa giá trị bí mật vào tài liệu hoặc mã nguồn.

`python3 scripts/build_sql_bundles.py` tái tạo `run.sql` và bước nâng cấp Phần 3 từ SQL nguồn. Dùng `--check` để kiểm tra đồng bộ hoặc `--database TEN_MOI` để xuất một bộ cài có tên schema khác. Quy trình tham khảo [hướng dẫn SQLTools](../docs/demo/Huong_dan_demo_MySQL_SQLTools.md).

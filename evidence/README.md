# Minh chứng thực thi

| Vị trí | Nội dung |
|---|---|
| [Biên bản kiểm tra ZIP ngày 28/11](final_verification/zip_20261128/tong_hop.txt) | 113 ca đạt trên MySQL 8.0.46, log Chrome A/B/C, ảnh, benchmark và hash của ZIP ở thời điểm chạy. Dùng hash trong biên bản để xác định phiên bản đã kiểm. |
| [SQL và đầu ra CLI ngày 28/11](dbms/cli_20261128/README.md) | Câu SQL, kết quả thô và đường dẫn đến 29 ảnh cửa sổ CLI cho Phần 1–2. |
| `dbms/vscode_20261121/` | SQLTools thật qua VS Code, kết quả CLI từng script, nâng cấp hai lượt và đối chiếu web từ bản giải nén |
| `final_verification/all_20261121.xml` và `.txt` | Lượt chạy đủ bộ test cùng các ca bộ cài và migration SQL |
| `dbms/cli_20261120/` | Câu SQL, kết quả và ảnh cửa sổ MySQL CLI trong lần chạy ngày 20/11/2026 |
| `dbms/index5_20261120/` | Ảnh trước/sau của năm phép đo chỉ mục |
| `queries/five_index_benchmark.json` | Câu truy vấn, dữ liệu tổng hợp, số đo và kế hoạch của năm chỉ mục |
| `app/p3_20261120/` | Ảnh Chrome của ba màn hình ứng dụng |
| `final_verification/all_20261120.xml` và `.txt` | Lượt chạy 107 ca trên MySQL 8.4.13, không FAIL, ERROR hoặc SKIP |
| `final_verification/browser_20261120.xml`, `role_20261120.xml`, `replay_20261120.xml`, `upgrade*.xml` | Các lượt chạy riêng sau khi mở rộng kiểm tra trình duyệt, quyền, gửi lặp và nâng cấp |
| `final_verification/zip_smoke_20261120.json` | Kiểm tra cài mới, HTTP và A/B/C từ ZIP đã giải nén |
| `dbms/manifest.json`, `report_assets/`, `queries/index_benchmark.json` | Minh chứng SQL và phép đo được sử dụng trong các phần của báo cáo trước lượt CLI; giữ để truy nguyên các hình và số liệu đang trích dẫn |

Các test tạo database/user tạm và dọn đúng tài nguyên của test; không reset database ứng dụng. Retry/commit mất kết nối có fault injection được ghi rõ trong mã test; các ca khóa, rollback và tranh chấp còn được kiểm tra trên MySQL thật. Hướng dẫn tái hiện: `tests/README.md` và `docs/demo/runbook.md`. Kết quả chỉ áp dụng cho các ca đã chạy.

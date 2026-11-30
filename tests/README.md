# Kiểm thử

Cài dependency từ `apps/backend/requirements-dev.lock`. Từ gốc dự án, với cấu hình MySQL demo trong `.env`:

```bash
apps/backend/.venv/bin/pip install -r apps/backend/requirements-dev.lock
set -a
. ./.env
set +a
export TD_TEST_DB_HOST="$DB_HOST" TD_TEST_DB_PORT="$DB_PORT"
export TD_TEST_DB_PASSWORD="$MYSQL_ROOT_PASSWORD"
TD_BROWSER_EVIDENCE_DIR=evidence/app apps/backend/.venv/bin/python -m pytest tests -q
```

Với MySQL riêng, đặt thêm TD_TEST_DB_OWNER và TD_TEST_DB_PASSWORD theo tài khoản có quyền tạo/xóa database và user tạm. Không in thông tin bí mật khi chia sẻ log.

| Thư mục | Nội dung |
|---|---|
| `api/` | HTTP, auth/CSRF, đầu vào, quyền, chống lặp và retry |
| `integration/` | Giao dịch nguyên tử, quyền runtime, rollback, tranh chấp, deadlock/lock timeout và ca biên |
| `sql/` | Ca P1–2 và bộ cài độc lập: seed, truy vấn, CRUD, trigger, routines, đồng bộ nguồn và migration chạy hai lần |
| `e2e/` | HTTP và Chrome, gồm đối chiếu ba màn hình Phần 3 |

Fixture dùng MySQL thật; mỗi ca tạo database `quan_net_test_<random>` và user riêng rồi dọn đúng tài nguyên đó. Không reset database demo. Retry/commit có fault injection để đo hành vi; các ca khóa, rollback và lỗi 1213/1205 còn chạy trên MySQL thật.

Ca trình duyệt cần Playwright và Chrome/Chromium. Kiểm thử bộ SQL độc lập cần chương trình `mysql` trong PATH. Thiếu TD_TEST_DB_PORT hoặc trình duyệt sẽ được ghi SKIP, không coi là PASS. Kết quả chính thức cần không SKIP. Clock cố định riêng cho ca trình duyệt để đối chiếu tiền; các ca biên thời gian có kiểm tra riêng.

Kết quả toàn bộ bản hiện hành: `evidence/final_verification/all_20261121.xml` và `all_20261121.txt`. Kết quả lưu ngày 20/11/2026: `evidence/final_verification/all_20261120.xml` và `all_20261120.txt`. Minh chứng API/Chrome được ghi vào `evidence/app/` khi đặt TD_BROWSER_EVIDENCE_DIR.

Kiểm tra giao diện và SQL ngày 29/11/2026 từ ZIP mới có 22 PASS, 0 FAIL, 0 SKIP. JUnit tại `evidence/final_verification/zip_20261129.xml`. Hai nhóm API và integration có log riêng cùng ngày. Lượt chạy toàn bộ bị ngắt trước tổng kết được lưu tại `interrupted_full_20261129.txt`, dùng để chẩn đoán.

# SQLTools ngày 29/11/2026

Ảnh thật từ VS Code, SQLTools 0.28.6, driver MySQL 0.6.7, MySQL 8.0.46. Instance luyện tập riêng cổng 14329, schema quan_net_btl2_vscode. Mỗi ảnh truy vấn có SQL cùng tên. bang_chi_tiet dùng Show Table Records và lọc MaDonHang bằng DH_P12_01.

T2 chạy từng bước trên cùng kết nối. Các ảnh t2_zero, t2_30000, t2_45000, t2_supprime, t2_rollback ghi tổng 0 → 30000 → 45000 → 0 rồi không còn đơn sau rollback. Các ảnh khoa_them, khoa_sua, khoa_xoa ghi lỗi từng DML. khoa_dau/dong và khoa_dau_sau/dong_sau chứng minh bảo toàn dữ liệu.

Mã đơn web tại ../../app/p3_20261129/verification.json. web_dau và web_dong chụp cùng mã lúc tổng 27000. Sau đó ca web tiếp tục xóa DV02 và tiếp nhận. Ảnh là trạng thái lúc chụp.

Để đọc metadata trigger, lượt chụp tạm cấp TRIGGER trên instance thử rồi thu hồi. Ảnh gia_sai và luong_sai tạm cấp UPDATE đúng cột giá/lương rồi thu hồi. Quyền lab phát hành không bao gồm các quyền này. Phép đo chỉ mục dùng database tổng hợp riêng, cấp SELECT tạm rồi thu hồi.

CALL trả một ô JSON. Dùng bảng web và verification.json để đọc đủ các ngày. Log CLI lịch sử được giữ trong thư mục ngày cũ.

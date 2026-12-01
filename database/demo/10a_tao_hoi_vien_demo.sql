-- Tạo hội viên mẫu một lần trên schema luyện tập của web.
-- Dùng mysql CLI ở chế độ batch với tài khoản MySQL quản trị có quyền
-- INSERT trên TAI_KHOAN và NGUOI_CHOI. Chạy nguyên tệp, không dùng --force.
-- Tài khoản web mẫu: hoivien_demo09 / HoiVienDemo09!
-- MaTaiKhoan = TKHVDEMO09. Số CCCD trong tệp là dữ liệu giả.

START TRANSACTION;

INSERT INTO TAI_KHOAN
    (MaTaiKhoan, TenDangNhap, MatKhauBam, Ten, TrangThai, MaNhomND)
VALUES
    ('TKHVDEMO09', 'hoivien_demo09',
     'scrypt:32768:8:1$wYxbIaPMEs6flnlg$a64e8218072a8a60d1d817249d3b58b455aafc07eaacc4d9832cb08e03bc4ed2e7a9c322fb675500c962c55c9c39ec3d8d5406f9eea4004f79559158058281c6',
     'Hội viên demo 09', 'HoatDong', 'HoiVien');

INSERT INTO NGUOI_CHOI (MaTaiKhoan, SoCCCD, SoDuVi, NgayDangKy)
VALUES ('TKHVDEMO09', '000000000909', 0, CURRENT_DATE());

COMMIT;

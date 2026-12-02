-- Đối chiếu phiên, biên lai và ví bằng các câu chỉ đọc trong SQLTools runtime.
-- Chọn từng khối rồi dùng Run Selected Query.

-- 1. Kiểm tra kết nối SQLTools đang trỏ đúng schema mà Flask sử dụng.
SELECT DATABASE() AS TenDatabase, CURRENT_USER() AS TaiKhoanMySQL;

-- 2. Sau khi tạo hội viên, chạy khối này để kiểm tra nhóm và số dư ban đầu.
--    Chạy lại sau khi nạp ví, thanh toán đơn và kết thúc phiên.
SELECT tk.MaTaiKhoan, tk.TenDangNhap, tk.MaNhomND, tk.TrangThai,
       nc.NgayDangKy, nc.SoDuVi
FROM TAI_KHOAN AS tk
JOIN NGUOI_CHOI AS nc ON nc.MaTaiKhoan = tk.MaTaiKhoan
WHERE tk.MaTaiKhoan = 'MA_HOI_VIEN_TU_WEB';

-- 3. Dán mã vừa nhận trên web vào WHERE. Chạy lại sau khi kết thúc.
--    Tại một thời điểm, kiểm tra từng mã phiên vãng lai hoặc hội viên.
SELECT p.MaPhien, p.MaNguoiChoi, p.HinhThucDangNhap, p.TienNapTruoc,
       p.TrangThaiPhien, p.MaMay, m.TrangThaiMay, p.DonGiaGioApDung,
       b.MaBienLai, b.TongTienGio, b.HinhThucThanhToan,
       b.TienNhan, b.TienHoan, b.TrangThaiBienLai
FROM PHIEN_SU_DUNG AS p
JOIN MAY_TRAM AS m ON m.MaMay = p.MaMay
LEFT JOIN BIEN_LAI_TIEN_MAY AS b ON b.MaPhien = p.MaPhien
WHERE p.MaPhien = 'MA_PHIEN_TU_WEB';

-- 4. Đọc lịch sử ví của hội viên demo. Đối chiếu mã phiên và mã đơn.
SELECT MaGiaoDich, LoaiGiaoDich, SoTien, TrangThaiGD, MaPhien, MaDonHang
FROM GIAO_DICH_VI
WHERE MaNguoiChoi = 'MA_HOI_VIEN_TU_WEB'
ORDER BY ThoiDiemGD, MaGiaoDich;


-- 5. Thay mã đơn để đối chiếu người chơi NULL, phiên, tiền món và tiền thu riêng.
SELECT d.MaDonHang, d.KenhDat, d.MaPhien, p.MaMay, p.MaNguoiChoi, d.TongTien,
       d.TrangThaiPhucVu, d.TrangThaiThanhToan, d.HinhThucThanhToan
FROM DON_GOI_DICH_VU AS d
LEFT JOIN PHIEN_SU_DUNG AS p ON p.MaPhien = d.MaPhien
WHERE d.MaDonHang = 'MA_DON_TU_WEB';

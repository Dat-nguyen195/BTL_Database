-- Dán đúng mã đơn từ web vào dòng WHERE. Chạy lại sau mỗi thao tác.
SELECT don.MaDonHang, don.TongTien, ct.MaDichVu, ct.SoLuong,
       ct.DonGiaBan, ct.ThanhTien, don.TrangThaiPhucVu, don.TrangThaiThanhToan
FROM DON_GOI_DICH_VU AS don
LEFT JOIN CHI_TIET_GOI_DICH_VU AS ct ON ct.MaDonHang = don.MaDonHang
WHERE don.MaDonHang = 'P8A7CC90C5F79D875D7A'
ORDER BY ct.MaDichVu;

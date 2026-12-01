-- Với đơn khác, dán mã từ web vào dòng WHERE. Chạy lại sau mỗi thao tác.
SELECT don.MaDonHang, don.TongTien, ct.MaDichVu, ct.SoLuong,
       ct.DonGiaBan, ct.ThanhTien, don.TrangThaiPhucVu, don.TrangThaiThanhToan
FROM DON_GOI_DICH_VU AS don
LEFT JOIN CHI_TIET_GOI_DICH_VU AS ct ON ct.MaDonHang = don.MaDonHang
WHERE don.MaDonHang = 'OFB2BDC4F01F754B61CC'
ORDER BY ct.MaDichVu;

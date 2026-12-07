-- 3.2 A: use KVWEB09 in web forms, run before/after each operation.
SELECT MaKhuVuc,TenKhuVuc,MoTaViTri FROM KHU_VUC WHERE MaKhuVuc='KVWEB09';

-- 3.2 B: replace both MA_DON_TU_WEB placeholders, run both after each edit.
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan,YeuCauTao
FROM DON_GOI_DICH_VU WHERE MaDonHang='OCC5A8EF0452CACDDBF6';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien
FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='OCC5A8EF0452CACDDBF6' ORDER BY MaDichVu;

-- 3.2 C: compare the same three dates and all five fields with the web.
CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22');

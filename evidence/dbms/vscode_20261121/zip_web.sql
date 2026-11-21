-- A_before
SELECT COUNT(*) AS A_before_ab83d1, MAX(TenKhuVuc) AS Ten FROM KHU_VUC WHERE MaKhuVuc='KVWEB09';

-- A_inserted
SELECT COUNT(*) AS A_inserted_ab83d1, MAX(TenKhuVuc) AS Ten FROM KHU_VUC WHERE MaKhuVuc='KVWEB09';

-- A_updated
SELECT COUNT(*) AS A_updated_ab83d1, MAX(TenKhuVuc) AS Ten FROM KHU_VUC WHERE MaKhuVuc='KVWEB09';

-- A_deleted
SELECT COUNT(*) AS A_deleted_ab83d1, MAX(TenKhuVuc) AS Ten FROM KHU_VUC WHERE MaKhuVuc='KVWEB09';

-- B_before
SELECT JSON_ARRAY(o.MaDonHang,CAST(o.TongTien AS SIGNED),o.TrangThaiPhucVu,
 l.MaDichVu,l.SoLuong,CAST(l.DonGiaBan AS SIGNED),CAST(l.ThanhTien AS SIGNED)) AS B_before_ab83d1
FROM DON_GOI_DICH_VU o LEFT JOIN CHI_TIET_GOI_DICH_VU l ON l.MaDonHang=o.MaDonHang
WHERE o.MaDonHang='O5CDC8AB1822AA0EF39B' ORDER BY l.MaDichVu;

-- B_inserted
SELECT JSON_ARRAY(o.MaDonHang,CAST(o.TongTien AS SIGNED),o.TrangThaiPhucVu,
 l.MaDichVu,l.SoLuong,CAST(l.DonGiaBan AS SIGNED),CAST(l.ThanhTien AS SIGNED)) AS B_inserted_ab83d1
FROM DON_GOI_DICH_VU o LEFT JOIN CHI_TIET_GOI_DICH_VU l ON l.MaDonHang=o.MaDonHang
WHERE o.MaDonHang='O5CDC8AB1822AA0EF39B' ORDER BY l.MaDichVu;

-- B_updated
SELECT JSON_ARRAY(o.MaDonHang,CAST(o.TongTien AS SIGNED),o.TrangThaiPhucVu,
 l.MaDichVu,l.SoLuong,CAST(l.DonGiaBan AS SIGNED),CAST(l.ThanhTien AS SIGNED)) AS B_updated_ab83d1
FROM DON_GOI_DICH_VU o LEFT JOIN CHI_TIET_GOI_DICH_VU l ON l.MaDonHang=o.MaDonHang
WHERE o.MaDonHang='O5CDC8AB1822AA0EF39B' ORDER BY l.MaDichVu;

-- B_deleted
SELECT JSON_ARRAY(o.MaDonHang,CAST(o.TongTien AS SIGNED),o.TrangThaiPhucVu,
 l.MaDichVu,l.SoLuong,CAST(l.DonGiaBan AS SIGNED),CAST(l.ThanhTien AS SIGNED)) AS B_deleted_ab83d1
FROM DON_GOI_DICH_VU o LEFT JOIN CHI_TIET_GOI_DICH_VU l ON l.MaDonHang=o.MaDonHang
WHERE o.MaDonHang='O5CDC8AB1822AA0EF39B' ORDER BY l.MaDichVu;

-- B_blocked
SELECT JSON_ARRAY(o.MaDonHang,CAST(o.TongTien AS SIGNED),o.TrangThaiPhucVu,
 l.MaDichVu,l.SoLuong,CAST(l.DonGiaBan AS SIGNED),CAST(l.ThanhTien AS SIGNED)) AS B_blocked_ab83d1
FROM DON_GOI_DICH_VU o LEFT JOIN CHI_TIET_GOI_DICH_VU l ON l.MaDonHang=o.MaDonHang
WHERE o.MaDonHang='O5CDC8AB1822AA0EF39B' ORDER BY l.MaDichVu;

-- C_revenue
CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22');

-- 2.3 / web C | Read-only. Three rows expected, net 67000, 50000, 0.
SELECT MaBienLai,ThoiDiemThanhToan,TongTienGio FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_P12_01';
SELECT MaDonHang,ThoiDiemThanhToan,TongTien,SoTienDaHoan FROM DON_GOI_DICH_VU WHERE MaDonHang IN ('DH_P12_01','DH_P12_02');
CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22');
-- Boundary: 31 rows.
CALL sp_bao_cao_doanh_thu_ngay('2026-10-01','2026-10-31');
-- Ví dụ sáu ngày tính cả hai đầu. Seed gốc không có doanh thu ngày 22–25/10.
CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-25');
-- Inventory: examples of DuHang (DV02), SapHet (DV04), HetHang (DV05).
SELECT MaDichVu,TenDichVu,SoLuongTon FROM DICH_VU WHERE MaNhomDV='NDV02' ORDER BY MaDichVu;
CALL sp_bao_cao_ton_dich_vu('NDV02',10);

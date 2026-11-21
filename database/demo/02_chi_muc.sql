-- 1.2 | Read-only. Each pair excludes/allows one real index, leaving other indexes intact.
-- Seed is tiny, so optimizer may choose a scan. See 30,000-row benchmark for timings.
SHOW INDEX FROM DICH_VU WHERE Key_name='ix_dich_vu_filter';
EXPLAIN ANALYZE SELECT MaDichVu FROM DICH_VU IGNORE INDEX (ix_dich_vu_filter) WHERE MaNhomDV='NDV02' AND TrangThaiKinhDoanh='DangKinhDoanh' AND GiaBanHienHanh BETWEEN 10000 AND 30000 ORDER BY GiaBanHienHanh, MaDichVu;
EXPLAIN ANALYZE SELECT MaDichVu FROM DICH_VU WHERE MaNhomDV='NDV02' AND TrangThaiKinhDoanh='DangKinhDoanh' AND GiaBanHienHanh BETWEEN 10000 AND 30000 ORDER BY GiaBanHienHanh, MaDichVu;

SHOW INDEX FROM DON_GOI_DICH_VU WHERE Key_name='ix_don_thoi_diem';
EXPLAIN ANALYZE SELECT MaDonHang,TongTien FROM DON_GOI_DICH_VU IGNORE INDEX (ix_don_thoi_diem) WHERE ThoiDiemDat >= '2026-10-20' AND ThoiDiemDat < '2026-10-21' ORDER BY ThoiDiemDat;
EXPLAIN ANALYZE SELECT MaDonHang,TongTien FROM DON_GOI_DICH_VU WHERE ThoiDiemDat >= '2026-10-20' AND ThoiDiemDat < '2026-10-21' ORDER BY ThoiDiemDat;

SHOW INDEX FROM BIEN_LAI_TIEN_MAY WHERE Key_name='ix_bien_lai_thanh_toan';
EXPLAIN ANALYZE SELECT MaBienLai,TongTienGio FROM BIEN_LAI_TIEN_MAY IGNORE INDEX (ix_bien_lai_thanh_toan) WHERE ThoiDiemThanhToan >= '2026-10-20' AND ThoiDiemThanhToan < '2026-10-21' ORDER BY ThoiDiemThanhToan;
EXPLAIN ANALYZE SELECT MaBienLai,TongTienGio FROM BIEN_LAI_TIEN_MAY WHERE ThoiDiemThanhToan >= '2026-10-20' AND ThoiDiemThanhToan < '2026-10-21' ORDER BY ThoiDiemThanhToan;

SHOW INDEX FROM GIAO_DICH_VI WHERE Key_name='ix_vi_nguoi_thoi_diem';
EXPLAIN ANALYZE SELECT MaGiaoDich,SoTien FROM GIAO_DICH_VI IGNORE INDEX (ix_vi_nguoi_thoi_diem) WHERE MaNguoiChoi='TK02' AND ThoiDiemGD >= '2026-10-01' AND ThoiDiemGD < '2026-11-01' ORDER BY ThoiDiemGD;
EXPLAIN ANALYZE SELECT MaGiaoDich,SoTien FROM GIAO_DICH_VI WHERE MaNguoiChoi='TK02' AND ThoiDiemGD >= '2026-10-01' AND ThoiDiemGD < '2026-11-01' ORDER BY ThoiDiemGD;

SHOW INDEX FROM CA_TRUC WHERE Key_name='ix_ca_khoang';
EXPLAIN ANALYZE SELECT MaCa FROM CA_TRUC IGNORE INDEX (ix_ca_khoang) WHERE ThoiDiemBatDau < '2026-10-27' AND ThoiDiemKetThuc > '2026-10-26' ORDER BY ThoiDiemBatDau;
EXPLAIN ANALYZE SELECT MaCa FROM CA_TRUC WHERE ThoiDiemBatDau < '2026-10-27' AND ThoiDiemKetThuc > '2026-10-26' ORDER BY ThoiDiemBatDau;

-- 2.2 T2 | Lab only. Execute WHOLE file in the same session; ROLLBACK all.
-- DV01 must exist; DH_SQL_T2 must be unused. Totals: 0 -> 30000 -> 45000 -> 0.
START TRANSACTION;
INSERT INTO DON_GOI_DICH_VU(MaDonHang,ThoiDiemDat,KenhDat,TongTien,TrangThaiPhucVu,TrangThaiThanhToan)
VALUES('DH_SQL_T2_02','2026-10-23 11:00:00','TaiQuay',0,'MoiDat','ChuaThanhToan');
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' ORDER BY MaDichVu;

INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES('DH_SQL_T2_02','DV01',2,15000);
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' ORDER BY MaDichVu;

UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=3 WHERE MaDonHang='DH_SQL_T2_02' AND MaDichVu='DV01';
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' ORDER BY MaDichVu;

DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' AND MaDichVu='DV01';
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' ORDER BY MaDichVu;

ROLLBACK;
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_SQL_T2_02' ORDER BY MaDichVu;

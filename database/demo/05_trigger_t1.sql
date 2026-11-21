-- 2.2 T1 | Lab only. Execute WHOLE file in one session. No permanent changes.
-- M04 and TK03 must exist. P_SQL_T1 and BL_SQL_T1 must be unused.
START TRANSACTION;
SELECT COUNT(*) AS BeforeInsert FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';
INSERT INTO PHIEN_SU_DUNG(MaPhien,MaMay,MaNguoiChoi,HinhThucDangNhap,ThoiDiemBatDau,ThoiDiemKetThuc,DonGiaGioApDung,TienNapTruoc,TienGiuCho,TongTienTamTinh,TrangThaiPhien)
VALUES('P_SQL_T1','M04',NULL,'MienPhi','2026-10-23 10:00:00','2026-10-23 11:00:00',0,0,0,0,'DaKetThuc');
INSERT INTO BIEN_LAI_TIEN_MAY(MaBienLai,MaPhien,ThoiDiemLap,TongTienGio,TienNhan,TienHoan,HinhThucThanhToan,TrangThaiBienLai,MaNhanVienThu)
VALUES('BL_SQL_T1','P_SQL_T1','2026-10-23 11:00:00',0,0,0,'MienPhi','ChuaThanhToan','TK03');
SELECT MaBienLai,TrangThaiBienLai,TienNhan,TienHoan FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';
UPDATE BIEN_LAI_TIEN_MAY SET TienNhan=1,TienHoan=1 WHERE MaBienLai='BL_SQL_T1';
SELECT MaBienLai,TrangThaiBienLai,TienNhan,TienHoan FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';
DELETE FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';
SELECT COUNT(*) AS AfterDelete FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_SQL_T1';
ROLLBACK;
SELECT COUNT(*) AS AfterRollback FROM PHIEN_SU_DUNG WHERE MaPhien='P_SQL_T1';

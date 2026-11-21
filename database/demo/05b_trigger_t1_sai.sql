-- 2.2 T1 | Lab only. Run separately. Seeded BL_P12_01 is already paid.
SELECT MaBienLai,TrangThaiBienLai,TienNhan,TienHoan FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_P12_01';
UPDATE BIEN_LAI_TIEN_MAY SET TienNhan=16000,TienHoan=1000 WHERE MaBienLai='BL_P12_01'; -- 60011
DELETE FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_P12_01'; -- 60011
SELECT MaBienLai,TrangThaiBienLai,TienNhan,TienHoan FROM BIEN_LAI_TIEN_MAY WHERE MaBienLai='BL_P12_01';

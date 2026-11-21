-- 2.2 T2 | Lab only. Run each DML separately; each must fail with 60011.
-- Seeded order is accepted and paid. Re-run the two SELECTs after each DML.
SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_P12_01';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01' ORDER BY MaDichVu;

INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES('DH_P12_01','DV04',1,18000);
UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=2 WHERE MaDonHang='DH_P12_01' AND MaDichVu='DV01';
DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01' AND MaDichVu='DV01';

SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_P12_01';
SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01' ORDER BY MaDichVu;

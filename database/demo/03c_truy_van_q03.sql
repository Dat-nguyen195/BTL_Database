-- Q03 | Chạy toàn bộ trên schema lab mới cài từ scripts/run.sql.
-- Dùng tài khoản cài đặt có quyền ghi phiên, đầu đơn và chi tiết đơn.
-- Giữ hai đơn DH_P12_01 và DH_P12_02 từ dữ liệu mẫu.
-- Kết quả: 9 nhóm, 13 đơn, tổng 482.000 đồng. ROLLBACK dọn dữ liệu đối chứng.
START TRANSACTION;

-- Hai phiên lịch sử để đơn tại máy tham chiếu đúng khóa ngoại.
INSERT INTO PHIEN_SU_DUNG
    (MaPhien, MaMay, ThoiDiemBatDau, ThoiDiemKetThuc,
     DonGiaGioApDung, HinhThucDangNhap, TienNapTruoc,
     TienGiuCho, TongTienTamTinh, TrangThaiPhien)
VALUES
    ('PH_Q03_20', 'M02', '2026-10-20 12:00:00', '2026-10-20 13:00:00',
     15000, 'TraTruoc', 15000, 0, 15000, 'DaKetThuc'),
    ('PH_Q03_21', 'M02', '2026-10-21 12:00:00', '2026-10-21 13:00:00',
     15000, 'TraTruoc', 15000, 0, 15000, 'DaKetThuc');

INSERT INTO DON_GOI_DICH_VU
    (MaDonHang, ThoiDiemDat, KenhDat, MaPhien, MaNhanVienXuLy,
     TongTien, TrangThaiPhucVu, TrangThaiThanhToan)
VALUES
    ('DH_DEMO_01', '2026-10-20 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_DEMO_02', '2026-10-21 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_DEMO_03', '2026-10-22 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_DEMO_04', '2026-10-23 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_DEMO_05', '2026-10-24 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_DEMO_06', '2026-10-25 10:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_A', '2026-10-20 11:30:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_B', '2026-10-20 12:10:00', 'TaiMay', 'PH_Q03_20', 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_C', '2026-10-20 13:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_D', '2026-09-30 23:59:59', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_E', '2026-12-01 00:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_F', '2026-11-30 23:59:59', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_G', '2026-10-21 11:00:00', 'TaiQuay', NULL, 'TK03', 0, 'MoiDat', 'ChuaThanhToan'),
    ('DH_Q3_H', '2026-10-21 12:10:00', 'TaiMay', 'PH_Q03_21', 'TK03', 0, 'MoiDat', 'ChuaThanhToan');

-- Trigger T2 tính tổng từ các món trước khi đơn được chốt.
INSERT INTO CHI_TIET_GOI_DICH_VU (MaDonHang, MaDichVu, SoLuong, DonGiaBan)
VALUES
    ('DH_DEMO_01', 'DV01', 1, 15000), ('DH_DEMO_01', 'DV06', 2, 10000),
    ('DH_DEMO_02', 'DV03', 2, 25000),
    ('DH_DEMO_03', 'DV02', 2, 12000), ('DH_DEMO_03', 'DV04', 1, 18000),
    ('DH_DEMO_04', 'DV01', 4, 15000),
    ('DH_DEMO_05', 'DV04', 1, 18000), ('DH_DEMO_05', 'DV06', 1, 10000),
    ('DH_DEMO_06', 'DV03', 3, 25000),
    ('DH_Q3_A', 'DV04', 1, 18000), ('DH_Q3_B', 'DV01', 2, 15000),
    ('DH_Q3_C', 'DV03', 4, 25000), ('DH_Q3_D', 'DV02', 1, 12000),
    ('DH_Q3_E', 'DV02', 1, 12000), ('DH_Q3_F', 'DV01', 1, 15000),
    ('DH_Q3_G', 'DV01', 1, 15000), ('DH_Q3_H', 'DV02', 1, 12000);

-- DH_Q3_C cố ý giữ ChuaThanhToan. Hai đơn ngoài kỳ vẫn được chốt.
UPDATE DON_GOI_DICH_VU
SET TrangThaiPhucVu = 'DaTiepNhan',
    TrangThaiThanhToan = 'DaThanhToan',
    HinhThucThanhToan = 'TienMat',
    ThoiDiemThanhToan = ThoiDiemDat
WHERE MaDonHang IN (
    'DH_DEMO_01', 'DH_DEMO_02', 'DH_DEMO_03', 'DH_DEMO_04', 'DH_DEMO_05', 'DH_DEMO_06',
    'DH_Q3_A', 'DH_Q3_B', 'DH_Q3_D', 'DH_Q3_E', 'DH_Q3_F', 'DH_Q3_G', 'DH_Q3_H'
);

SELECT DATE(d.ThoiDiemDat) AS NgayDat, d.KenhDat,
       COUNT(d.MaDonHang) AS SoLuongDon, SUM(d.TongTien) AS TongTienDonHang
FROM DON_GOI_DICH_VU d
WHERE d.TrangThaiThanhToan = 'DaThanhToan'
  AND d.ThoiDiemDat >= '2026-10-01 00:00:00'
  AND d.ThoiDiemDat <= '2026-11-30 23:59:59'
GROUP BY DATE(d.ThoiDiemDat), d.KenhDat
ORDER BY NgayDat DESC, TongTienDonHang DESC;

ROLLBACK;

-- Q02 | Chạy toàn bộ trên schema lab mới cài từ scripts/run.sql.
-- Dùng tài khoản cài đặt có quyền INSERT trên DICH_VU.
-- Dữ liệu đối chứng chỉ tồn tại trong giao dịch này. Kết quả: 5 món.
START TRANSACTION;

INSERT INTO DICH_VU
    (MaDichVu, TenDichVu, GiaBanHienHanh, SoLuongTon,
     TrangThaiKinhDoanh, MaNhomDV, MaDonVi)
VALUES
    ('Q2MIN', 'Món biên dưới', 10000, 20, 'DangKinhDoanh', 'NDV01', 'DVT01'),
    ('Q2MAX', 'Món biên trên', 50000, 20, 'DangKinhDoanh', 'NDV01', 'DVT01'),
    ('Q2TIE', 'Món đồng giá', 15000, 20, 'DangKinhDoanh', 'NDV01', 'DVT01'),
    ('Q2OFF', 'Món ngừng bán', 25000, 20, 'NgungKinhDoanh', 'NDV01', 'DVT01'),
    ('Q2LOW', 'Món dưới khoảng', 9000, 20, 'DangKinhDoanh', 'NDV01', 'DVT01'),
    ('Q2HIGH', 'Món trên khoảng', 51000, 20, 'DangKinhDoanh', 'NDV01', 'DVT01');

-- Q2MAX, DV03, DV01, Q2TIE, Q2MIN
SELECT d.MaDichVu, d.TenDichVu, ndv.TenNhomDV, dvt.TenDonVi,
       d.GiaBanHienHanh, d.SoLuongTon
FROM DICH_VU d
JOIN NHOM_DICH_VU ndv ON d.MaNhomDV = ndv.MaNhomDV
JOIN DON_VI_TINH dvt ON d.MaDonVi = dvt.MaDonVi
WHERE d.TrangThaiKinhDoanh = 'DangKinhDoanh'
  AND d.MaNhomDV = 'NDV01'
  AND d.GiaBanHienHanh BETWEEN 10000 AND 50000
ORDER BY d.GiaBanHienHanh DESC, d.MaDichVu ASC;

ROLLBACK;

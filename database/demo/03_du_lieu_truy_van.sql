-- 1.3 | Read-only. Snapshot source rows. Run queries in ../05_queries/01_operations.sql
-- and ../05_queries/02_reports.sql. Q04 TK03: 1 shift / 5 hours; Q05 TK09: 250000.
SELECT MaMay, MaKhuVuc, MaNhomMay, TrangThaiMay FROM MAY_TRAM ORDER BY MaMay;
SELECT MaKhuVuc, TenKhuVuc FROM KHU_VUC ORDER BY MaKhuVuc;
SELECT MaDichVu, MaNhomDV, GiaBanHienHanh, TrangThaiKinhDoanh FROM DICH_VU ORDER BY MaDichVu;
SELECT MaNhomDV, TenNhomDV FROM NHOM_DICH_VU ORDER BY MaNhomDV;
SELECT MaDonHang, ThoiDiemDat, KenhDat, TongTien, TrangThaiThanhToan FROM DON_GOI_DICH_VU ORDER BY MaDonHang;
SELECT MaCa, ThoiDiemBatDau, ThoiDiemKetThuc FROM CA_TRUC ORDER BY MaCa;
SELECT MaNhanVien, MaCa, MaKhuVuc FROM PHAN_CONG_TRUC ORDER BY MaNhanVien, MaCa, MaKhuVuc;
SELECT MaTaiKhoan, SoDuVi FROM NGUOI_CHOI ORDER BY MaTaiKhoan;
SELECT MaGiaoDich, MaNguoiChoi, ThoiDiemGD, TrangThaiGD FROM GIAO_DICH_VI ORDER BY MaGiaoDich;

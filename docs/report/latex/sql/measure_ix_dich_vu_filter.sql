SELECT MaDichVu FROM DICH_VU WHERE MaNhomDV='N01' AND TrangThaiKinhDoanh='DangKinhDoanh' AND GiaBanHienHanh BETWEEN 10000 AND 30000 ORDER BY GiaBanHienHanh, MaDichVu;

CREATE INDEX ix_dich_vu_filter ON DICH_VU(MaNhomDV,TrangThaiKinhDoanh,GiaBanHienHanh,MaDichVu);

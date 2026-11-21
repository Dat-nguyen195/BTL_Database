SELECT MaGiaoDich, SoTien FROM GIAO_DICH_VI WHERE MaNguoiChoi='U017' AND ThoiDiemGD >= '2026-10-01' AND ThoiDiemGD < '2026-11-01' ORDER BY ThoiDiemGD;

CREATE INDEX ix_vi_nguoi_thoi_diem ON GIAO_DICH_VI(MaNguoiChoi,ThoiDiemGD);

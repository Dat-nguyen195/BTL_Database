SELECT MaDonHang, TongTien FROM DON_GOI_DICH_VU WHERE ThoiDiemDat >= '2026-10-05' AND ThoiDiemDat < '2026-10-06' ORDER BY ThoiDiemDat;

CREATE INDEX ix_don_thoi_diem ON DON_GOI_DICH_VU(ThoiDiemDat);

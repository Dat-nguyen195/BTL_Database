-- 2.4 | Read-only. Expected values: 15000, NULL, 52000, NULL.
SELECT MaGiaoDich,LoaiGiaoDich,SoTien,ThoiDiemGD FROM GIAO_DICH_VI WHERE MaNguoiChoi='TK02' ORDER BY ThoiDiemGD;
SELECT fn_tong_chi_vi_rong('TK02','2026-10-01','2026-11-01') AS TongChi,
       fn_tong_chi_vi_rong('TK_NONE','2026-10-01','2026-11-01') AS NguoiKhongTonTai;
SELECT MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01' ORDER BY MaDichVu;
SELECT fn_tong_tien_don('DH_P12_01') AS TongTien,
       fn_tong_tien_don('DH_NONE') AS DonKhongTonTai;

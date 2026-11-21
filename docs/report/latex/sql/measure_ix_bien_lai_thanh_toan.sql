SELECT MaBienLai, TongTienGio FROM BIEN_LAI_TIEN_MAY WHERE ThoiDiemThanhToan >= '2026-10-05' AND ThoiDiemThanhToan < '2026-10-06' ORDER BY ThoiDiemThanhToan;

CREATE INDEX ix_bien_lai_thanh_toan ON BIEN_LAI_TIEN_MAY(ThoiDiemThanhToan);

SELECT MaCa FROM CA_TRUC WHERE ThoiDiemBatDau < '2026-10-06' AND ThoiDiemKetThuc > '2026-10-05' ORDER BY ThoiDiemBatDau;

CREATE INDEX ix_ca_khoang ON CA_TRUC(ThoiDiemBatDau,ThoiDiemKetThuc);

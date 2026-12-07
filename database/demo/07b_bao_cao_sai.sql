-- 2.3 | Run separately, each must SIGNAL 60001.
CALL sp_bao_cao_doanh_thu_ngay('2026-10-22','2026-10-20');
CALL sp_bao_cao_doanh_thu_ngay('2026-10-01','2026-11-01'); -- 32 calendar days
CALL sp_bao_cao_doanh_thu_ngay(NULL,'2026-10-22');
CALL sp_bao_cao_ton_dich_vu('NDV02',-1);

SELECT VERSION() AS MySQL, DATABASE() AS SchemaName;
SELECT ROUTINE_NAME, ROUTINE_TYPE
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
  AND ROUTINE_NAME IN (
    'sp_bao_cao_doanh_thu_ngay', 'sp_bao_cao_ton_dich_vu',
    'fn_tong_chi_vi_rong', 'fn_tong_tien_don'
  )
ORDER BY ROUTINE_TYPE DESC, ROUTINE_NAME;

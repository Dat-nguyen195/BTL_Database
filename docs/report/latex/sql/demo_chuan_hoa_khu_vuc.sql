-- 2.1 | Requires demo schema and unused KVSQL09. Execute in order, autocommit=1.
-- For each call read the record afterwards. Immediate cleanup with last CALL.
SELECT MaKhuVuc,TenKhuVuc,MoTaViTri FROM KHU_VUC WHERE MaKhuVuc='KVSQL09';
CALL sp_khu_vuc_insert(' kvsql09 ','Khu thử SQLTools','Tầng 2');
SELECT MaKhuVuc,TenKhuVuc,MoTaViTri FROM KHU_VUC WHERE MaKhuVuc='KVSQL09';
CALL sp_khu_vuc_update('kvsql09','Khu thử đã sửa','Tầng 3');
SELECT MaKhuVuc,TenKhuVuc,MoTaViTri FROM KHU_VUC WHERE MaKhuVuc='KVSQL09';
CALL sp_khu_vuc_delete('kvsql09');
SELECT COUNT(*) AS ConLai FROM KHU_VUC WHERE MaKhuVuc='KVSQL09';

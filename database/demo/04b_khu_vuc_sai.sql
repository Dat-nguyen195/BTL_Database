-- 2.1 | Run one statement at a time. Pause 04 after INSERT for duplicate case.
CALL sp_khu_vuc_insert('KVSQL09','Trùng mã','Tầng 1'); -- must fail when KVSQL09 exists
CALL sp_khu_vuc_update('KV_NONE','Không có',NULL); -- must fail
CALL sp_khu_vuc_delete('KV01'); -- must fail; seeded workstations or assignments
SELECT MaKhuVuc,TenKhuVuc,MoTaViTri FROM KHU_VUC WHERE MaKhuVuc IN ('KV01','KVSQL09');

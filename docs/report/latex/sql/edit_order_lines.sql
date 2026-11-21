-- Người gọi sở hữu transaction và khóa đầu đơn trước khi gọi.
-- Procedure dùng quyền definer để giới hạn UPDATE/DELETE của runtime.
DELIMITER $$
DROP PROCEDURE IF EXISTS `sp_sua_chi_tiet_don`$$
CREATE PROCEDURE `sp_sua_chi_tiet_don`(
 IN pDon VARCHAR(20), IN pDichVu VARCHAR(10), IN pThaoTac VARCHAR(10), IN pSoLuong INT
)
BEGIN
 DECLARE vTrangThai VARCHAR(20);
 DECLARE vThanhToan VARCHAR(20);
 DECLARE vGia DECIMAL(10,0);
 DECLARE vSoDong INT DEFAULT 0;
 SELECT TrangThaiPhucVu, TrangThaiThanhToan INTO vTrangThai, vThanhToan
 FROM DON_GOI_DICH_VU WHERE MaDonHang=pDon FOR UPDATE;
 IF vTrangThai IS NULL OR vTrangThai <> 'MoiDat' OR vThanhToan <> 'ChuaThanhToan' THEN
   SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60011, MESSAGE_TEXT='IMMUTABLE_DOCUMENT';
 END IF;
 IF pThaoTac IS NULL OR pThaoTac NOT IN ('insert','update','delete') OR (pThaoTac <> 'delete' AND (pSoLuong IS NULL OR pSoLuong < 1)) THEN
   SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60001, MESSAGE_TEXT='INVALID_INPUT';
 END IF;
 -- Đơn cũ chưa có dấu vết: lưu các dòng đang tồn tại trước lần sửa đầu tiên.
 UPDATE DON_GOI_DICH_VU SET YeuCauTao=(SELECT JSON_OBJECTAGG(MaDichVu,SoLuong)
   FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon)
   WHERE MaDonHang=pDon AND YeuCauTao IS NULL;
 SELECT COUNT(*) INTO vSoDong FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
 IF pThaoTac='insert' THEN
   SELECT GiaBanHienHanh INTO vGia FROM DICH_VU WHERE MaDichVu=pDichVu AND TrangThaiKinhDoanh='DangKinhDoanh';
   IF vGia IS NULL THEN SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60002, MESSAGE_TEXT='NOT_FOUND'; END IF;
   INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES(pDon,pDichVu,pSoLuong,vGia);
 ELSE
   IF vSoDong=0 THEN SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60002, MESSAGE_TEXT='NOT_FOUND'; END IF;
   IF pThaoTac='update' THEN
     UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=pSoLuong WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
   ELSE
     IF (SELECT COUNT(*) FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon) <= 1 THEN
       SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60001, MESSAGE_TEXT='INVALID_INPUT: don phai con mot dong';
     END IF;
     DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
   END IF;
 END IF;
END$$
DELIMITER ;

-- Người gọi sở hữu transaction và khóa đầu đơn trước khi gọi.
-- Procedure dùng quyền definer để giới hạn UPDATE/DELETE của runtime.
DELIMITER $$
-- Khi cài lại, xóa định nghĩa thủ tục cũ trước khi tạo phiên bản bên dưới.
DROP PROCEDURE IF EXISTS `sp_sua_chi_tiet_don`$$
-- Ví dụ: CALL sp_sua_chi_tiet_don('DH_DEMO', 'DV01', 'update', 3)
-- nghĩa là đặt số lượng DV01 trong đơn DH_DEMO thành 3.
CREATE PROCEDURE `sp_sua_chi_tiet_don`(
 IN pDon VARCHAR(20), IN pDichVu VARCHAR(10), IN pThaoTac VARCHAR(10), IN pSoLuong INT
)
BEGIN
 DECLARE vTrangThai VARCHAR(20);
 DECLARE vThanhToan VARCHAR(20);
 DECLARE vGia DECIMAL(10,0);
 DECLARE vSoDong INT DEFAULT 0;
 -- FOR UPDATE giữ khóa dòng đầu đơn đến khi giao dịch kết thúc,
 -- để thu ngân khác muốn tiếp nhận cùng đơn phải chờ thao tác sửa hoàn tất.
 SELECT TrangThaiPhucVu, TrangThaiThanhToan INTO vTrangThai, vThanhToan
 FROM DON_GOI_DICH_VU WHERE MaDonHang=pDon FOR UPDATE;
 -- Chỉ đơn đang mới đặt và chưa thanh toán mới được sửa. SIGNAL báo lỗi và dừng thủ tục.
 IF vTrangThai IS NULL OR vTrangThai <> 'MoiDat' OR vThanhToan <> 'ChuaThanhToan' THEN
   SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60011, MESSAGE_TEXT='IMMUTABLE_DOCUMENT';
 END IF;
 -- Thêm hoặc sửa cần số lượng ít nhất là 1. Xóa dùng mã đơn và mã món để tìm dòng.
 IF pThaoTac IS NULL OR pThaoTac NOT IN ('insert','update','delete') OR (pThaoTac <> 'delete' AND (pSoLuong IS NULL OR pSoLuong < 1)) THEN
   SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60001, MESSAGE_TEXT='INVALID_INPUT';
 END IF;
 -- Với đơn cũ có YeuCauTao là NULL, lưu số lượng theo mã món trước lần sửa đầu tiên.
 -- Ví dụ, {"DV01": 2} ghi nhận đơn có 2 phần DV01 tại thời điểm đó.
 UPDATE DON_GOI_DICH_VU SET YeuCauTao=(SELECT JSON_OBJECTAGG(MaDichVu,SoLuong)
   FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon)
   WHERE MaDonHang=pDon AND YeuCauTao IS NULL;
 -- Đếm theo cả mã đơn và mã món vì cùng một món có thể xuất hiện ở nhiều đơn.
 SELECT COUNT(*) INTO vSoDong FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
 IF pThaoTac='insert' THEN
   -- THÊM: lấy giá hiện hành của món đang bán và lưu giá đó trên dòng mới.
   SELECT GiaBanHienHanh INTO vGia FROM DICH_VU WHERE MaDichVu=pDichVu AND TrangThaiKinhDoanh='DangKinhDoanh';
   IF vGia IS NULL THEN SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60002, MESSAGE_TEXT='NOT_FOUND'; END IF;
   INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES(pDon,pDichVu,pSoLuong,vGia);
 ELSE
   IF vSoDong=0 THEN SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60002, MESSAGE_TEXT='NOT_FOUND'; END IF;
   IF pThaoTac='update' THEN
     -- SỬA: ghi số lượng mới, giữ đơn giá đã bán. Trigger T2 tự cập nhật tổng đơn.
     -- Ví dụ, tăng từ 2 lên 3 phần giá 15.000 đồng thì tổng chỉ tăng thêm 15.000 đồng.
     UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=pSoLuong WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
   ELSE
     -- XÓA: đếm tất cả dòng món của đơn. Nếu chỉ còn một dòng thì phải giữ lại,
     -- kể cả khi dòng đó có số lượng lớn hơn 1.
     IF (SELECT COUNT(*) FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon) <= 1 THEN
       SIGNAL SQLSTATE '45000' SET MYSQL_ERRNO=60001, MESSAGE_TEXT='INVALID_INPUT: don phai con mot dong';
     END IF;
     DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang=pDon AND MaDichVu=pDichVu;
   END IF;
 END IF;
END$$
DELIMITER ;

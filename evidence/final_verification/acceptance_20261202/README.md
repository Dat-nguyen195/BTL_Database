# Biên bản nghiệm thu độc lập ngày 02/12/2026

**Chấp nhận bản mã nguồn cho demo web và offline. Tạm hoãn bàn giao gói ZIP và nghiệm thu triển khai thực tế.**

## Kiểm thử web và MySQL

| Môi trường tách riêng | Số ca đạt | Lỗi, thất bại, bỏ qua | Minh chứng mới |
| --- | ---: | --- | --- |
| MySQL Community 8.0.46, Chrome | 118 | 0, 0, 0 | [JUnit](mysql80.xml) · [Hai phiên Chrome](web-mysql80.json) |
| Container MySQL 8.4.13 theo README, Chrome | 118 | 0, 0, 0 | [JUnit](mysql84.xml) · [Hai phiên Chrome](web-mysql84.json) |

Đã chạy toàn bộ thư mục tests ở cả hai phiên bản. Có 118 ca riêng biệt. Cả hai lần chạy ghi nhận 424 cảnh báo. Hợp các testcase trong năm JUnit của lần bàn giao trước cũng khớp đủ 118 ca thu thập từ mã nguồn.

Trên web, thu ngân và quản lý tạo hội viên. Đơn hai món có tổng 39.000 đồng. Ví ghi một lần trừ tiền món, còn 61.000 đồng, rồi còn 46.000 đồng khi thu phí chơi một giờ. Ca khách vãng lai ghi nhận 15.000 đồng tiền món, 15.000 đồng tiền máy và hoàn 15.000 đồng từ khoản trả trước 30.000 đồng. Bộ hồi quy bao gồm phân quyền, rollback khi trùng CCCD, thanh toán đồng thời và khóa sửa đơn sau tiếp nhận.

## Khôi phục offline

Nhập snapshot của đơn OCOPYAE2A9AE218 vào MySQL 8.0.46 tạm, xuất lại rồi nhập sang một schema mới. Cả hai schema đều có hai dòng món với tổng 39.000 đồng. SHA-256 của dữ liệu xuất theo thứ tự khóa chính khớp nhau và khớp giá trị đã ghi trong biên bản gốc, `e741b863981b4d46036a22495eefd692dcdbb30433d5da038839d40e770d869e`. Chrome đăng nhập bằng thu ngân và đọc được hai dòng món trên bản khôi phục. Đã nhập cùng snapshot vào MySQL 8.4.13 và đọc được đơn 39.000 đồng. [Ảnh Chrome từ lượt nghiệm thu](offline-order.png)

## Các điều kiện bàn giao còn mở

1. **Gói bàn giao.** README dòng 22 hướng dẫn dùng gói ZIP trong dist. Kiểm tra bên trong gói hiện có cho thấy thiếu dịch vụ tạo hội viên, migration 02_members, script demo_snapshot, hướng dẫn Oracle/offline và unit btl2-web. File main.js trong ZIP khác mã đang được kiểm thử. Cần đóng gói lại, cập nhật checksum và chạy thử tạo hội viên, xuất/khôi phục từ thư mục giải nén sạch.
2. **Đổi mật khẩu trước khi mở cloud.** Script rotate_cloud_demo_passwords chọn toàn bộ TAI_KHOAN ở dòng 25. Trên schema thử có 10 tài khoản seed và 1 hội viên vừa thêm, script đã đổi cả 11. Cần giới hạn theo danh sách tài khoản seed và kiểm thử hội viên tạo sau vẫn đăng nhập bằng mật khẩu cũ.
3. **Oracle Cloud và LAN.** Đã xem cấu hình và hướng dẫn. Cần chủ tenancy xác minh tài nguyên miễn phí, URL HTTPS, SSH tunnel bằng SQLTools và kiểm tra giao dịch qua hai thiết bị. Chưa có kết quả chạy trên OCI hoặc nhiều laptop qua LAN trong lượt nghiệm thu này.

Lượt kiểm thử sử dụng các MySQL tách riêng trên loopback với dữ liệu giả. [Hồ sơ lần bàn giao trước](../shared_20261202/README.md)

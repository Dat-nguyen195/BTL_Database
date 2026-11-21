-- Run once via mysql CLI as administrator after scripts/run.sql succeeds.
-- For a differently named schema or accounts, edit this local copy consistently.
-- MySQL prints two random passwords. Copy them privately; do not save the output.
CREATE USER 'quan_net_vscode_app'@'%' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, EXECUTE ON `quan_net_btl2_vscode`.* TO 'quan_net_vscode_app'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.DON_GOI_DICH_VU TO 'quan_net_vscode_app'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.CHI_TIET_GOI_DICH_VU TO 'quan_net_vscode_app'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.PHIEU_KHO TO 'quan_net_vscode_app'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.CHI_TIET_PHIEU_KHO TO 'quan_net_vscode_app'@'%';

CREATE USER 'quan_net_vscode_lab'@'%' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, EXECUTE ON `quan_net_btl2_vscode`.* TO 'quan_net_vscode_lab'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.PHIEN_SU_DUNG TO 'quan_net_vscode_lab'@'%';
GRANT INSERT, UPDATE, DELETE ON `quan_net_btl2_vscode`.BIEN_LAI_TIEN_MAY TO 'quan_net_vscode_lab'@'%';
GRANT INSERT ON `quan_net_btl2_vscode`.DON_GOI_DICH_VU TO 'quan_net_vscode_lab'@'%';
GRANT INSERT, UPDATE, DELETE ON `quan_net_btl2_vscode`.CHI_TIET_GOI_DICH_VU TO 'quan_net_vscode_lab'@'%';
GRANT UPDATE ON `quan_net_btl2_vscode`.MAY_TRAM TO 'quan_net_vscode_lab'@'%';

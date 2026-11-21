"""Capture real mysql CLI windows on an isolated, disposable seeded database."""
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from bootstrap_backend import initialize
from seed_demo_p12 import apply_seed

OUT = ROOT/'evidence/dbms/cli_20261120'


def capture(database, name, sql):
    sql_file, output, image = (OUT/(name+ext) for ext in ('.sql', '.txt', '.png'))
    sql_file.write_text(sql.strip()+'\n')
    marker = OUT/(name+'.done')
    if marker.exists():
        marker.unlink()
    title = 'MySQL_CLI_' + name
    env = os.environ.copy()
    env['MYSQL_PWD'] = env['TD_TEST_DB_PASSWORD']
    command = ('printf "MySQL CLI: %s\\n\\n" "$1"; cat "$2"; printf "\\n"; '
               'mysql --protocol=tcp -h "$3" -P "$4" -u "$5" -D "$6" --table --force < "$2" 2>&1 | tee "$7"; touch "$8"')
    proc = subprocess.Popen(['xterm','-title',title,'-geometry','170x44','-hold','-e','bash','-c',command,
        'capture',title,str(sql_file),env['TD_TEST_DB_HOST'],env['TD_TEST_DB_PORT'],
        env.get('TD_TEST_DB_OWNER','root'),database,str(output),str(marker)], env=env,
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        window = None
        for _ in range(100):
            tree = subprocess.check_output(['xwininfo','-root','-tree'], text=True)
            matches = [line.strip().split()[0] for line in tree.splitlines() if '"'+title+'"' in line]
            if matches:
                window = matches[0]
            if window and marker.exists():
                break
            time.sleep(.1)
        if not window or not marker.exists():
            raise RuntimeError('CLI capture did not complete: '+name)
        time.sleep(.3)
        subprocess.run(['import','-window',window,str(image)],check=True)
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        if marker.exists():
            marker.unlink()


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    conn=mysql.connector.connect(host=os.environ['TD_TEST_DB_HOST'],port=int(os.environ['TD_TEST_DB_PORT']),
        user=os.getenv('TD_TEST_DB_OWNER','root'),password=os.environ['TD_TEST_DB_PASSWORD'],use_pure=True,autocommit=True)
    database='btl2_cli_'+secrets.token_hex(6)
    try:
        initialize(conn,database)
        apply_seed(conn)
        cases = [
            ('metadata', "SHOW TABLES; SELECT COUNT(*) AS SoBang FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE(); SELECT COUNT(*) AS SoCheck FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE() AND CONSTRAINT_TYPE='CHECK';"),
            ('check_multiple_tables', "SELECT MaDichVu,GiaBanHienHanh,SoLuongTon FROM DICH_VU WHERE MaDichVu='DV01'; SELECT MaTaiKhoan,LuongCoBan FROM NHAN_VIEN WHERE MaTaiKhoan='TK03'; UPDATE DICH_VU SET GiaBanHienHanh=-1 WHERE MaDichVu='DV01'; UPDATE NHAN_VIEN SET LuongCoBan=-1 WHERE MaTaiKhoan='TK03'; SELECT MaDichVu,GiaBanHienHanh,SoLuongTon FROM DICH_VU WHERE MaDichVu='DV01'; SELECT MaTaiKhoan,LuongCoBan FROM NHAN_VIEN WHERE MaTaiKhoan='TK03';"),
        ]
        names=['img_02_dbms_constraints','routines_created','triggers_created','q01_data','img_04_q01',
               'q02_data','img_05_q02','q03_data','img_06_q03','q04_data','img_07_q04','q05_data','img_08_q05',
               'img_09_crud_insert','img_10_crud_update','img_11_crud_delete','img_12_trigger_t1','trigger_t1_valid',
               'trigger_t2_before','img_13_trigger_t2','trigger_t2_errors','img_14_sp_doanh_thu',
               'img_15_sp_ton_kho','img_16_fn_chi_vi','img_17_fn_tien_don']
        cases.extend((name,(ROOT/'evidence/dbms'/(name+'.sql')).read_text()) for name in names)
        pair = "SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_EVIDENCE'; SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_EVIDENCE';"
        blocked_pair = "SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_P12_01'; SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01'; "
        cases.extend([
            ('t2_01_before', pair),
            ('t2_02_insert', "INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES('DH_EVIDENCE','DV01',2,15000); " + pair),
            ('t2_03_update', "UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=3 WHERE MaDonHang='DH_EVIDENCE' AND MaDichVu='DV01'; " + pair),
            ('t2_04_delete', "DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_EVIDENCE' AND MaDichVu='DV01'; " + pair),
            ('t2_05_blocked', "SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_P12_01'; SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01'; UPDATE CHI_TIET_GOI_DICH_VU SET SoLuong=2 WHERE MaDonHang='DH_P12_01'; SELECT MaDonHang,TongTien,TrangThaiPhucVu,TrangThaiThanhToan FROM DON_GOI_DICH_VU WHERE MaDonHang='DH_P12_01'; SELECT MaDonHang,MaDichVu,SoLuong,DonGiaBan,ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01';"),
            ('t2_06_blocked_insert', blocked_pair + "INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES('DH_P12_01','DV04',1,18000); " + blocked_pair),
            ('t2_07_blocked_delete', blocked_pair + "DELETE FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='DH_P12_01' AND MaDichVu='DV01'; " + blocked_pair),
            ('area_assignment_blocked', "CALL sp_khu_vuc_insert('KV98','Khu thử phân công','Tầng 4'); INSERT INTO PHAN_CONG_TRUC(MaNhanVien,MaCa,MaKhuVuc) VALUES('TK03','CA01','KV98'); SELECT MaNhanVien,MaCa,MaKhuVuc FROM PHAN_CONG_TRUC WHERE MaKhuVuc='KV98'; CALL sp_khu_vuc_delete('KV98'); SELECT MaKhuVuc,TenKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV98';"),
        ])
        for name,sql in cases:
            capture(database,name,sql)
        print('Captured CLI cases:',len(cases))
    finally:
        cur=conn.cursor()
        cur.execute(f'DROP DATABASE IF EXISTS `{database}`')
        cur.close()
        conn.close()


if __name__=='__main__':
    main()

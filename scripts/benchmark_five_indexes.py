"""Measure five index needs in a disposable synthetic MySQL database."""
import hashlib
import json
import os
import secrets
import time
import subprocess
import tempfile
from pathlib import Path

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ('ix_dich_vu_filter', 'DICH_VU', '(MaNhomDV,TrangThaiKinhDoanh,GiaBanHienHanh,MaDichVu)',
     "SELECT MaDichVu FROM DICH_VU WHERE MaNhomDV='N01' AND TrangThaiKinhDoanh='DangKinhDoanh' AND GiaBanHienHanh BETWEEN 10000 AND 30000 ORDER BY GiaBanHienHanh, MaDichVu"),
    ('ix_don_thoi_diem', 'DON_GOI_DICH_VU', '(ThoiDiemDat)',
     "SELECT MaDonHang, TongTien FROM DON_GOI_DICH_VU WHERE ThoiDiemDat >= '2026-10-05' AND ThoiDiemDat < '2026-10-06' ORDER BY ThoiDiemDat"),
    ('ix_bien_lai_thanh_toan', 'BIEN_LAI_TIEN_MAY', '(ThoiDiemThanhToan)',
     "SELECT MaBienLai, TongTienGio FROM BIEN_LAI_TIEN_MAY WHERE ThoiDiemThanhToan >= '2026-10-05' AND ThoiDiemThanhToan < '2026-10-06' ORDER BY ThoiDiemThanhToan"),
    ('ix_vi_nguoi_thoi_diem', 'GIAO_DICH_VI', '(MaNguoiChoi,ThoiDiemGD)',
     "SELECT MaGiaoDich, SoTien FROM GIAO_DICH_VI WHERE MaNguoiChoi='U017' AND ThoiDiemGD >= '2026-10-01' AND ThoiDiemGD < '2026-11-01' ORDER BY ThoiDiemGD"),
    ('ix_ca_khoang', 'CA_TRUC', '(ThoiDiemBatDau,ThoiDiemKetThuc)',
     "SELECT MaCa FROM CA_TRUC WHERE ThoiDiemBatDau < '2026-10-06' AND ThoiDiemKetThuc > '2026-10-05' ORDER BY ThoiDiemBatDau"),
]


def screenshot_mysql(database, name, phase, query):
    """Capture an actual mysql CLI window while the benchmark DB exists."""
    if not os.getenv('TD_INDEX_SCREENSHOTS'):
        return
    out = Path(os.environ['TD_INDEX_SCREENSHOTS'])
    out.mkdir(parents=True, exist_ok=True)
    title = 'BTL2_' + name + '_' + phase
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.sql') as sql:
        sql.write('EXPLAIN ANALYZE ' + query + ';\n')
        sql.flush()
        env = os.environ.copy()
        env['MYSQL_PWD'] = env['TD_TEST_DB_PASSWORD']
        command = 'printf "MySQL CLI: %s\\n\\n" "$1"; cat "$2"; printf "\\n"; mysql --protocol=tcp -h "$3" -P "$4" -u "$5" -D "$6" --table < "$2"'
        process = subprocess.Popen(['xterm', '-title', title, '-geometry', '170x44', '-hold', '-e',
            'bash', '-c', command, 'capture', title, sql.name, env['TD_TEST_DB_HOST'], env['TD_TEST_DB_PORT'],
            env.get('TD_TEST_DB_OWNER', 'root'), database], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            window = None
            for _ in range(30):
                tree = subprocess.check_output(['xwininfo', '-root', '-tree'], text=True)
                matching = [line.strip().split()[0] for line in tree.splitlines() if '"'+title+'"' in line]
                if matching:
                    window = matching[0]
                    break
                time.sleep(.1)
            if not window:
                raise RuntimeError('Could not find MySQL CLI window')
            time.sleep(1)
            subprocess.run(['import', '-window', window, str(out/(name+'_'+phase+'.png'))], check=True)
        finally:
            process.terminate()
            process.wait(timeout=5)


def run():
    conn = mysql.connector.connect(host=os.environ['TD_TEST_DB_HOST'], port=int(os.environ['TD_TEST_DB_PORT']),
        user=os.getenv('TD_TEST_DB_OWNER', 'root'), password=os.environ['TD_TEST_DB_PASSWORD'],
        use_pure=True, autocommit=True)
    cur = conn.cursor()
    database = 'btl2_index5_' + secrets.token_hex(6)
    try:
        cur.execute(f'CREATE DATABASE `{database}`')
        cur.execute(f'USE `{database}`')
        for ddl in [
            'CREATE TABLE DICH_VU (MaDichVu VARCHAR(10) PRIMARY KEY, MaNhomDV VARCHAR(10), TrangThaiKinhDoanh VARCHAR(20), GiaBanHienHanh INT)',
            'CREATE TABLE DON_GOI_DICH_VU (MaDonHang VARCHAR(20) PRIMARY KEY, ThoiDiemDat DATETIME, TongTien INT)',
            'CREATE TABLE BIEN_LAI_TIEN_MAY (MaBienLai VARCHAR(20) PRIMARY KEY, ThoiDiemThanhToan DATETIME, TongTienGio INT)',
            'CREATE TABLE GIAO_DICH_VI (MaGiaoDich VARCHAR(20) PRIMARY KEY, MaNguoiChoi VARCHAR(15), ThoiDiemGD DATETIME, SoTien INT)',
            'CREATE TABLE CA_TRUC (MaCa VARCHAR(20) PRIMARY KEY, ThoiDiemBatDau DATETIME, ThoiDiemKetThuc DATETIME)',
        ]:
            cur.execute(ddl)
        from datetime import datetime, timedelta
        start = datetime(2026, 10, 1)
        for offset in range(0, 30000, 1000):
            ids = range(offset, offset+1000)
            times = [(i, start + timedelta(minutes=i*2)) for i in ids]
            cur.executemany('INSERT INTO DICH_VU VALUES (%s,%s,%s,%s)', [(f'D{i:07}', f'N{i%40:02}', 'DangKinhDoanh' if i%3 else 'NgungKinhDoanh', 5000+(i%80)*500) for i in ids])
            cur.executemany('INSERT INTO DON_GOI_DICH_VU VALUES (%s,%s,%s)', [(f'O{i:07}', t, i%100000) for i,t in times])
            cur.executemany('INSERT INTO BIEN_LAI_TIEN_MAY VALUES (%s,%s,%s)', [(f'B{i:07}', t, i%100000) for i,t in times])
            cur.executemany('INSERT INTO GIAO_DICH_VI VALUES (%s,%s,%s,%s)', [(f'G{i:07}', f'U{i%200:03}', t, i%100000) for i,t in times])
            cur.executemany('INSERT INTO CA_TRUC VALUES (%s,%s,%s)', [(f'C{i:07}', t, t+timedelta(hours=4)) for i,t in times])
        cases = []
        for name, table, columns, query in CASES:
            case = {'index': f'CREATE INDEX {name} ON {table}{columns}', 'query': query, 'table_rows': 30000, 'iterations': 10}
            for phase in ('before', 'after'):
                if phase == 'after':
                    cur.execute(case['index'])
                    cur.execute(f'ANALYZE TABLE {table}')
                    cur.fetchall()
                cur.execute('EXPLAIN ANALYZE '+query)
                plan = '\n'.join(row[0] for row in cur.fetchall())
                start_time = time.perf_counter()
                for _ in range(case['iterations']):
                    cur.execute(query)
                    rows = cur.fetchall()
                duration = (time.perf_counter()-start_time)*1000/case['iterations']
                case[phase] = {'mean_ms': duration, 'rows': len(rows), 'result_sha256': hashlib.sha256(repr(rows).encode()).hexdigest(), 'plan': plan}
                screenshot_mysql(database, name, phase, query)
            if case['before']['result_sha256'] != case['after']['result_sha256']:
                raise RuntimeError('Index changed results: ' + name)
            cases.append(case)
        output = {'mysql_version': conn.get_server_info(), 'dataset': 'synthetic, disposable', 'cases': cases}
        path = ROOT/'evidence/queries/five_index_benchmark.json'
        path.write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
        print('Saved measurements:', path)
    finally:
        cur.execute(f'DROP DATABASE IF EXISTS `{database}`')
        cur.close()
        conn.close()


if __name__ == '__main__':
    run()

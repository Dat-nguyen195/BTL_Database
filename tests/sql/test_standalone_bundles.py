"""Exercise the same mysql client batch files used during the VS Code demo."""
import json
import os
import shutil
import subprocess
import sys
from uuid import uuid4

import pytest

from build_sql_bundles import ROOT, installer, migration


def mysql_batch(script, database=None):
    binary = shutil.which('mysql')
    if not binary:
        pytest.skip('Install the mysql CLI to verify standalone SQL')
    args = [binary, '--protocol=TCP', '--batch', '--skip-column-names', '--raw',
            '--default-character-set=utf8mb4',
            '--host=' + os.getenv('TD_TEST_DB_HOST', '127.0.0.1'),
            '--port=' + os.environ['TD_TEST_DB_PORT'],
            '--user=' + os.getenv('TD_TEST_DB_OWNER', 'root')]
    if database:
        args.append('--database=' + database)
    return subprocess.run(args, input=script, capture_output=True, encoding='utf-8',
                          env={**os.environ, 'MYSQL_PWD': os.getenv('TD_TEST_DB_PASSWORD', '')})


def test_sql_bundles_match_sources():
    subprocess.run([sys.executable, str(ROOT / 'scripts/build_sql_bundles.py'), '--check'],
                   check=True)


def test_mysql_cli_can_install_seed_and_retry_safely(db_conn, sql):
    schema = 'btl2_bundle_' + uuid4().hex[:12]
    script = installer(schema)
    try:
        result = mysql_batch(script)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == f'{schema}\t23'
        assert sql(f"SELECT COUNT(*) AS n FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='{schema}' AND COLUMN_NAME='YeuCauTao'") == [{'n': 1}]
        assert sql(f"SELECT COUNT(*) AS n FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA='{schema}' AND CONSTRAINT_TYPE='CHECK'") == [{'n': 36}]
        assert sql(f"SELECT COUNT(*) AS n FROM `{schema}`.DON_GOI_DICH_VU") == [{'n': 2}]
        rerun = mysql_batch(script)
        assert rerun.returncode != 0 and 'ERROR 1007' in rerun.stderr
        report = mysql_batch("CALL sp_bao_cao_doanh_thu_ngay('2026-10-20','2026-10-22');", schema)
        assert report.returncode == 0, report.stderr
        assert [d['DoanhThuRong'] for d in json.loads(report.stdout)] == [67000, 50000, 0]
        assert mysql_batch("CALL sp_bao_cao_doanh_thu_ngay('2026-10-01','2026-11-01');", schema).returncode
        sql(f"""INSERT INTO `{schema}`.DON_GOI_DICH_VU
                (MaDonHang,ThoiDiemDat,KenhDat,TongTien,TrangThaiPhucVu,TrangThaiThanhToan)
                VALUES('DR_TEST',NOW(),'TaiQuay',0,'MoiDat','ChuaThanhToan')""")
        edit = mysql_batch("CALL sp_sua_chi_tiet_don('DR_TEST','DV01','insert',2);", schema)
        assert edit.returncode == 0, edit.stderr
        assert sql(f"SELECT TongTien FROM `{schema}`.DON_GOI_DICH_VU WHERE MaDonHang='DR_TEST'")[0]['TongTien'] == 30000
    finally:
        sql(f'DROP DATABASE IF EXISTS `{schema}`')


def test_mysql_cli_upgrade_twice_preserves_legacy_data(db_conn, sql):
    from src.config import Config

    schema = Config.DB_NAME
    assert mysql_batch("ALTER TABLE DON_GOI_DICH_VU DROP COLUMN YeuCauTao;"
                       "DROP PROCEDURE sp_sua_chi_tiet_don;", schema).returncode == 0
    legacy = installer('unused').split('-- BEGIN 06_procedures/05_reports_p12.sql\n')[1].split('-- END', 1)[0]
    assert mysql_batch(legacy.replace('>= 31', '> 31'), schema).returncode == 0
    seed = (ROOT / 'database/04_seed/03_p12_demo_seed.sql').read_text()
    assert mysql_batch(seed, schema).returncode == 0
    columns = 'MaDonHang,ThoiDiemDat,MaNhanVienXuLy,TongTien,TrangThaiPhucVu,TrangThaiThanhToan'
    before_headers = sql(f'SELECT {columns} FROM DON_GOI_DICH_VU ORDER BY MaDonHang')
    before_lines = sql('SELECT * FROM CHI_TIET_GOI_DICH_VU ORDER BY MaDonHang,MaDichVu')
    for _ in range(2):
        result = mysql_batch(migration(), schema)
        assert result.returncode == 0, result.stderr
        assert before_headers == sql(f'SELECT {columns} FROM DON_GOI_DICH_VU ORDER BY MaDonHang')
        assert before_lines == sql('SELECT * FROM CHI_TIET_GOI_DICH_VU ORDER BY MaDonHang,MaDichVu')
        assert sql('SELECT YeuCauTao FROM DON_GOI_DICH_VU') == [{'YeuCauTao': None}] * 2

    from src.db import get_db_connection
    runtime = get_db_connection()
    try:
        with runtime.cursor() as cursor:
            cursor.execute("CALL sp_bao_cao_doanh_thu_ngay('2026-10-01','2026-10-31')")
            assert len(json.loads(cursor.fetchone()[0])) == 31
            while cursor.nextset():
                cursor.fetchall()
            cursor.execute("SHOW GRANTS")
            grants = '\n'.join(row[0] for row in cursor.fetchall())
            assert 'SELECT, EXECUTE' in grants and 'UPDATE' not in grants and 'DELETE' not in grants
    finally:
        runtime.close()

import json

import mysql.connector
import pytest

from tests_helpers import login_as
from upgrade_daily_revenue import upgrade
from bootstrap_backend import ROOT, sql_statements


def test_daily_revenue_api_matches_call_and_inclusive_limit(client, db_conn):
    login_as(client)
    cur = db_conn.cursor()
    cur.callproc('sp_bao_cao_doanh_thu_ngay', ('2026-10-20', '2026-10-22'))
    expected = json.loads(next(cur.stored_results()).fetchone()[0])
    response = client.get('/api/v1/reports/revenue-daily?FromDate=2026-10-20&ToDate=2026-10-22')
    assert response.status_code == 200
    assert response.json['data'] == expected
    assert client.get('/api/v1/reports/revenue-daily?FromDate=2026-10-01&ToDate=2026-10-31').status_code == 200
    assert client.get('/api/v1/reports/revenue-daily?FromDate=2026-10-01&ToDate=2026-11-01').status_code == 422
    cur.callproc('sp_bao_cao_doanh_thu_ngay', ('2026-10-01', '2026-10-31'))
    assert len(json.loads(next(cur.stored_results()).fetchone()[0])) == 31
    with pytest.raises(mysql.connector.Error) as error:
        cur.callproc('sp_bao_cao_doanh_thu_ngay', ('2026-10-01', '2026-11-01'))
    assert error.value.errno == 60001
    cur.close()


def test_daily_revenue_player_forbidden(client):
    login_as(client, 'player1')
    assert client.get('/api/v1/reports/revenue-daily?FromDate=2026-10-20&ToDate=2026-10-22').status_code == 403


def test_upgrade_twice_preserves_data_and_runtime_access(client, db_conn):
    from seed_demo_p12 import apply_seed
    apply_seed(db_conn)
    cur = db_conn.cursor()
    cur.execute('SELECT DATABASE()')
    database = cur.fetchone()[0]
    # Recreate the prior 32-inclusive-day implementation on this disposable copy.
    source = (ROOT/'database/06_procedures/05_reports_p12.sql').read_text().replace(
        'DATEDIFF(pNgayKetThuc, pNgayBatDau) >= 31', 'DATEDIFF(pNgayKetThuc, pNgayBatDau) > 31')
    for statement in sql_statements(source):
        if statement.startswith(('DROP PROCEDURE IF EXISTS `sp_bao_cao_doanh_thu_ngay`', 'CREATE PROCEDURE `sp_bao_cao_doanh_thu_ngay`')):
            cur.execute(statement)
    cur.callproc('sp_bao_cao_doanh_thu_ngay', ('2026-10-01', '2026-11-01'))
    assert len(json.loads(next(cur.stored_results()).fetchone()[0])) == 32
    queries = ['SELECT * FROM NGUOI_CHOI ORDER BY MaTaiKhoan',
               'SELECT * FROM DON_GOI_DICH_VU ORDER BY MaDonHang',
               'SELECT * FROM CHI_TIET_GOI_DICH_VU ORDER BY MaDonHang, MaDichVu']
    before = []
    for query in queries:
        cur.execute(query)
        before.append(cur.fetchall())
    upgrade(db_conn, database)
    upgrade(db_conn, database)
    for query, expected in zip(queries, before):
        cur.execute(query)
        assert cur.fetchall() == expected
    login_as(client)
    assert client.get('/api/v1/reports/revenue-daily?FromDate=2026-10-20&ToDate=2026-10-22').status_code == 200
    cur.close()

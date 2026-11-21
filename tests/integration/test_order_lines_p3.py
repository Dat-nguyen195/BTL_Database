from tests_helpers import login_as
from upgrade_order_lines import upgrade
from concurrent.futures import ThreadPoolExecutor
import mysql.connector
import pytest


def test_edit_lines_trigger_and_original_replay(client, sql):
    token = login_as(client)
    headers = {'X-CSRF-Token': token}
    payload = {'MaDonHang': 'O_P3_TEST', 'KenhDat': 'TaiQuay', 'MaPhien': None,
               'Lines': [{'MaDichVu': 'DV01', 'SoLuong': 1}]}
    base = '/api/v1/orders/O_P3_TEST'
    assert client.post('/api/v1/orders', json=payload, headers=headers).status_code == 201
    def check(expected, length):
        result = client.get(base).json['data']
        assert result['TongTien'] == expected and len(result['Lines']) == length
        assert sql("SELECT TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang='O_P3_TEST'")[0]['TongTien'] == expected
        assert len(sql("SELECT * FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='O_P3_TEST'")) == length
    check(15000, 1)
    assert client.post(base+'/lines/DV02', json={'SoLuong': 2}, headers=headers).status_code == 200
    check(39000, 2)
    assert client.post(base+'/lines/DV02', json={'SoLuong': 2}, headers=headers).status_code == 409
    check(39000, 2)
    assert client.patch(base+'/lines/DV02', json={'SoLuong': 2147483647}, headers=headers).status_code == 422
    check(39000, 2)
    replay = client.post('/api/v1/orders', json=payload, headers=headers)
    assert replay.status_code == 200 and replay.json['meta']['replayed']
    changed = dict(payload, Lines=[{'MaDichVu': 'DV01', 'SoLuong': 2}])
    assert client.post('/api/v1/orders', json=changed, headers=headers).status_code == 409
    assert client.patch(base+'/lines/DV02', json={'SoLuong': 1}, headers=headers).status_code == 200
    check(27000, 2)
    assert client.patch(base+'/lines/DV02', json={'SoLuong': 1}, headers=headers).status_code == 200
    check(27000, 2)
    assert client.delete(base+'/lines/DV02', json={}, headers=headers).status_code == 200
    check(15000, 1)
    assert client.delete(base+'/lines/DV02', json={}, headers=headers).status_code == 404
    check(15000, 1)
    assert client.delete(base+'/lines/DV01', json={}, headers=headers).status_code == 422
    check(15000, 1)
    assert client.post(base+'/accept', json={}, headers=headers).status_code == 200
    assert client.post(base+'/lines/DV02', json={'SoLuong': 1}, headers=headers).status_code == 409
    check(15000, 1)


def test_null_operation_is_rejected(db_conn):
    cur = db_conn.cursor()
    cur.execute("INSERT INTO DON_GOI_DICH_VU(MaDonHang,ThoiDiemDat,KenhDat,TongTien,TrangThaiPhucVu,TrangThaiThanhToan,SoTienDaHoan) VALUES('O_NULL',NOW(),'TaiQuay',0,'MoiDat','ChuaThanhToan',0)")
    cur.execute("INSERT INTO CHI_TIET_GOI_DICH_VU(MaDonHang,MaDichVu,SoLuong,DonGiaBan) VALUES('O_NULL','DV01',1,15000)")
    with pytest.raises(mysql.connector.Error) as error:
        cur.callproc('sp_sua_chi_tiet_don', ('O_NULL', 'DV01', None, None))
    assert error.value.errno == 60001
    cur.execute("SELECT TongTien FROM DON_GOI_DICH_VU WHERE MaDonHang='O_NULL'")
    assert cur.fetchone()[0] == 15000
    cur.close()


def test_upgrade_twice_and_legacy_snapshot(client, db_conn, sql):
    token = login_as(client)
    headers = {'X-CSRF-Token': token}
    payload = {'MaDonHang': 'O_OLD', 'KenhDat': 'TaiQuay', 'MaPhien': None, 'Lines': [{'MaDichVu': 'DV01', 'SoLuong': 1}]}
    assert client.post('/api/v1/orders', json=payload, headers=headers).status_code == 201
    cur = db_conn.cursor()
    cur.execute('ALTER TABLE DON_GOI_DICH_VU DROP COLUMN YeuCauTao')
    cur.execute('SELECT DATABASE()')
    database = cur.fetchone()[0]
    queries = ['SELECT * FROM DON_GOI_DICH_VU ORDER BY MaDonHang',
               'SELECT * FROM CHI_TIET_GOI_DICH_VU ORDER BY MaDonHang,MaDichVu',
               'SELECT * FROM NGUOI_CHOI ORDER BY MaTaiKhoan']
    before = []
    for query in queries:
        cur.execute(query)
        before.append(cur.fetchall())
    upgrade(db_conn, database)
    upgrade(db_conn, database)
    for query, expected in zip(queries, before):
        # YeuCauTao is the sole added column on the old order header.
        cur.execute(query)
        actual = cur.fetchall()
        if 'DON_GOI_DICH_VU ORDER' in query:
            actual = [row[:-1] for row in actual]
        assert actual == expected
    assert client.post('/api/v1/orders/O_OLD/lines/DV02', json={'SoLuong': 1}, headers=headers).status_code == 200
    replay = client.post('/api/v1/orders', json=payload, headers=headers)
    assert replay.status_code == 200 and replay.json['meta']['replayed']
    cur.close()


def test_edit_competes_with_accept(app, client, sql):
    token = login_as(client)
    payload = {'MaDonHang': 'O_RACE', 'KenhDat': 'TaiQuay', 'MaPhien': None, 'Lines': [{'MaDichVu': 'DV01', 'SoLuong': 1}]}
    assert client.post('/api/v1/orders', json=payload, headers={'X-CSRF-Token': token}).status_code == 201
    def execute(kind):
        with app.test_client() as other:
            csrf = login_as(other)
            url = '/api/v1/orders/O_RACE/' + ('accept' if kind == 'accept' else 'lines/DV02')
            return other.post(url, json={} if kind == 'accept' else {'SoLuong': 1}, headers={'X-CSRF-Token': csrf}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(execute, kind) for kind in ('accept', 'edit')]
        statuses = [f.result() for f in futures]
    assert statuses[0] == 200 and statuses[1] in (200, 409)
    lines = sql("SELECT MaDichVu, SoLuong, ThanhTien FROM CHI_TIET_GOI_DICH_VU WHERE MaDonHang='O_RACE'")
    header = sql("SELECT TongTien, TrangThaiPhucVu FROM DON_GOI_DICH_VU WHERE MaDonHang='O_RACE'")[0]
    assert header['TrangThaiPhucVu'] == 'DaTiepNhan'
    assert header['TongTien'] == sum(row['ThanhTien'] for row in lines)
    assert len(lines) == (2 if statuses[1] == 200 else 1)


def test_edit_lines_player_forbidden(client):
    token = login_as(client, 'player1')
    response = client.post('/api/v1/orders/O_NONE/lines/DV01', json={'SoLuong': 1}, headers={'X-CSRF-Token': token})
    assert response.status_code == 403


def test_edit_lines_cashier_allowed(client):
    token = login_as(client, 'cashier1')
    headers = {'X-CSRF-Token': token}
    payload = {'MaDonHang': 'O_CASHIER', 'KenhDat': 'TaiQuay', 'MaPhien': None, 'Lines': [{'MaDichVu': 'DV01', 'SoLuong': 1}]}
    assert client.post('/api/v1/orders', json=payload, headers=headers).status_code == 201
    result = client.post('/api/v1/orders/O_CASHIER/lines/DV02', json={'SoLuong': 1}, headers=headers)
    assert result.status_code == 200 and result.json['data']['TongTien'] == 27000

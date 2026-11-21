from tests_helpers import login_as


def test_area_crud_through_runtime_and_procedures(client, sql):
    token = login_as(client)
    headers = {'X-CSRF-Token': token}
    base = '/api/v1/areas'
    payload = {'MaKhuVuc': 'KV99', 'TenKhuVuc': 'Khu thử', 'MoTaViTri': 'Tầng 2'}
    assert client.get(base).status_code == 200
    assert client.post(base, json=payload, headers=headers).status_code == 200
    assert sql("SELECT TenKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV99'")[0]['TenKhuVuc'] == 'Khu thử'
    assert client.post(base, json=payload, headers=headers).status_code == 409
    assert client.patch(base+'/KV99', json={'TenKhuVuc': 'Khu mới', 'MoTaViTri': 'Tầng 3'}, headers=headers).status_code == 200
    assert sql("SELECT TenKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV99'")[0]['TenKhuVuc'] == 'Khu mới'
    assert client.delete(base+'/KV01', json={}, headers=headers).status_code == 409
    assert client.delete(base+'/KV99', json={}, headers=headers).status_code == 200
    assert not sql("SELECT MaKhuVuc FROM KHU_VUC WHERE MaKhuVuc='KV99'")
    assert client.delete(base+'/KV99', json={}, headers=headers).status_code == 404


def test_area_access_forbidden_to_player(client):
    token = login_as(client, 'player1')
    assert client.get('/api/v1/areas').status_code == 403
    assert client.post('/api/v1/areas', json={'MaKhuVuc': 'KV99', 'TenKhuVuc': 'X'}, headers={'X-CSRF-Token': token}).status_code == 403


def test_area_access_forbidden_to_cashier(client):
    token = login_as(client, 'cashier1')
    assert client.get('/api/v1/areas').status_code == 403
    assert client.post('/api/v1/areas', json={'MaKhuVuc': 'KV99', 'TenKhuVuc': 'X'}, headers={'X-CSRF-Token': token}).status_code == 403

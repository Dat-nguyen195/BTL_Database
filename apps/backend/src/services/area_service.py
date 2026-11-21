"""Management of areas through the three P2.1 procedures."""
from src.auth import require_roles, transaction_identity
from src.db import get_db_connection
from src.repositories.core import all_rows
from src.services.transaction import run_in_transaction
from src.validation import fields, identifier, text


def list_areas(user):
    require_roles(user, 'QuanLy')
    conn = get_db_connection()
    try:
        return all_rows(conn, 'SELECT MaKhuVuc, TenKhuVuc, MoTaViTri FROM KHU_VUC ORDER BY MaKhuVuc')
    finally:
        conn.close()


def change_area(action, key, body, user):
    identifier(key, 'MaKhuVuc', 10)
    if action == 'delete':
        fields(body, set())
        args = (key,)
    else:
        fields(body, {'TenKhuVuc', 'MoTaViTri'}, {'TenKhuVuc'})
        name = text(body['TenKhuVuc'], 'TenKhuVuc', 60)
        location = text(body.get('MoTaViTri'), 'MoTaViTri', 255, nullable=True)
        args = (key, name, location)

    def execute(conn):
        require_roles(transaction_identity(conn, user), 'QuanLy')
        cur = conn.cursor()
        try:
            cur.callproc('sp_khu_vuc_' + action, args)
            results = [result.fetchall() for result in cur.stored_results()]
            if len(results) != 1 or len(results[0]) != 1:
                raise ValueError('Unexpected area procedure result')
        finally:
            cur.close()
        return all_rows(conn, 'SELECT MaKhuVuc, TenKhuVuc, MoTaViTri FROM KHU_VUC ORDER BY MaKhuVuc')

    return run_in_transaction(execute)

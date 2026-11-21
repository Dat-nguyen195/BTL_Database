"""Install order-edit support into an explicitly named existing database.

Back up first. MySQL DDL commits implicitly; rerunning resumes after an
interruption. Existing rows remain unchanged until their first edit.
"""
import argparse
import os
import re
import mysql.connector
from bootstrap_backend import ROOT, sql_statements


def upgrade(conn, database):
    if not re.fullmatch(r'[a-zA-Z0-9_]{1,64}', database):
        raise ValueError('Invalid database name')
    cur = conn.cursor()
    try:
        cur.execute(f'USE `{database}`')
        cur.execute("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=%s AND table_name='DON_GOI_DICH_VU' AND column_name='YeuCauTao'", (database,))
        if cur.fetchone()[0] == 0:
            cur.execute('ALTER TABLE DON_GOI_DICH_VU ADD COLUMN YeuCauTao JSON NULL')
        source = (ROOT/'database/06_procedures/06_edit_order_lines.sql').read_text(encoding='utf-8-sig')
        for statement in sql_statements(source):
            cur.execute(statement)
    finally:
        cur.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', required=True)
    args = parser.parse_args()
    conn = mysql.connector.connect(host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', '3306')), user=os.getenv('DB_OWNER_USER', 'root'),
        password=os.getenv('DB_OWNER_PASSWORD', ''), use_pure=True)
    try:
        upgrade(conn, args.database)
        print('Updated order editing:', args.database)
    finally:
        conn.close()

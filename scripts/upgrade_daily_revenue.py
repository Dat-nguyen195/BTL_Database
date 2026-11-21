"""Replace only the daily revenue routine on an explicitly named database.

MySQL routine DDL commits implicitly. Run with an administrative account after
backing up the target; this script does not alter tables, data, or app grants.
"""
import argparse
import os
import re

import mysql.connector
from bootstrap_backend import ROOT, sql_statements


def upgrade(conn, database):
    if not re.fullmatch(r'[a-zA-Z0-9_]{1,64}', database):
        raise ValueError('Invalid database name')
    source = (ROOT / 'database/06_procedures/05_reports_p12.sql').read_text(encoding='utf-8-sig')
    statements = list(sql_statements(source))
    selected = [s for s in statements if re.match(
        r'^(DROP PROCEDURE IF EXISTS|CREATE PROCEDURE) `sp_bao_cao_doanh_thu_ngay`', s, re.I)]
    if len(selected) != 2:
        raise ValueError('Expected one DROP and one CREATE for daily revenue')
    cur = conn.cursor()
    try:
        cur.execute(f'USE `{database}`')
        for statement in selected:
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
        print('Updated daily revenue procedure:', args.database)
    finally:
        conn.close()

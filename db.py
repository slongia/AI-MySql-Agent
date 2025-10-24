
import os, pymysql
from contextlib import contextmanager
def get_conn():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", ""),
        cursorclass=pymysql.cursors.Cursor,
        autocommit=False,
    )
@contextmanager
def cursor():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            yield cur
            conn.commit()
    except Exception:
        conn.rollback(); raise
    finally: conn.close()
def fetchall(sql: str, params=None, max_rows=2000):
    with cursor() as cur:
        cur.execute(sql, params or ())
        rows = cur.fetchmany(size=max_rows)
        headers = [d[0] for d in cur.description] if cur.description else []
        return rows, headers
def execute(sql: str, params=None):
    with cursor() as cur:
        result = cur.execute(sql, params or ())
        return result
def get_schema_snapshot():
    q = '''
    SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_DEFAULT, EXTRA
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
    ORDER BY TABLE_NAME, ORDINAL_POSITION
    '''
    rows, _ = fetchall(q)
    tables = {}
    for (schema, t, c, typ, null, key, default, extra) in rows:
        tables.setdefault(t, []).append({
            "name": c, "type": typ, "nullable": null, "key": key, "default": default, "extra": extra
        })
    return tables

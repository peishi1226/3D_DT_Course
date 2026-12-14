import psycopg
from config import DB

def run_sql(path):
    '''Run a whole .sql file (several statements) and commit.'''
    with psycopg.connect(DB) as conn:
        conn.execute(open(path, encoding='utf-8').read())

def scalar(sql):
    '''Return the first value of a query, e.g. a row count.'''
    with psycopg.connect(DB) as conn:
        return conn.execute(sql).fetchone()[0]

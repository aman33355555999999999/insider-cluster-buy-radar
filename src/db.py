import os
import psycopg2
from psycopg2.extras import execute_values

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/radar")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS insider_trades (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(16) NOT NULL,
    insider_name VARCHAR(120) NOT NULL,
    title VARCHAR(80),
    transaction_date DATE NOT NULL,
    transaction_type CHAR(1) NOT NULL CHECK (transaction_type IN ('P', 'S')),
    shares BIGINT NOT NULL,
    price NUMERIC(12, 2) NOT NULL,
    total_value NUMERIC(16, 2) GENERATED ALWAYS AS (shares * price) STORED,
    UNIQUE (ticker, insider_name, transaction_date, transaction_type, shares)
);

CREATE INDEX IF NOT EXISTS idx_trades_ticker_date
ON insider_trades (ticker, transaction_date DESC);
"""

def get_conn():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_SQL)
        conn.commit()

def upsert_trades(rows: list[tuple]):
    """rows: [(ticker, insider_name, title, transaction_date, 'P', shares, price), ...]"""
    sql = """
    INSERT INTO insider_trades
        (ticker, insider_name, title, transaction_date, transaction_type, shares, price)
    VALUES %s
    ON CONFLICT DO NOTHING;
    """
    with get_conn() as conn, conn.cursor() as cur:
        execute_values(cur, sql, rows)
        conn.commit()
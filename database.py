"""資料層：僅負責 SQLite SQL 操作（建表、新增、查詢、標記售出）。"""

from contextlib import closing
import sqlite3
from typing import Optional

import config


def _connect(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    """建立刊登資料表（若尚不存在）。"""
    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                condition TEXT NOT NULL,
                price INTEGER NOT NULL,
                is_sold INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def insert_listing(
    description: str,
    title: str,
    category: str,
    condition: str,
    price: int,
    db_path: Optional[str] = None,
) -> int:
    """新增一筆刊登並回傳自動產生的編號。"""
    with closing(_connect(db_path)) as conn:
        cursor = conn.execute(
            """
            INSERT INTO listings (description, title, category, condition, price, is_sold)
            VALUES (?, ?, ?, ?, ?, 0)
            """,
            (description, title, category, condition, price),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_unsold_listings(
    category: Optional[str] = None,
    db_path: Optional[str] = None,
) -> list[dict]:
    """查詢尚未售出的刊登（可選擇依類別篩選）。"""
    with closing(_connect(db_path)) as conn:
        if category:
            rows = conn.execute(
                """
                SELECT id, description, title, category, condition, price, is_sold
                FROM listings
                WHERE is_sold = 0 AND category = ?
                """,
                (category,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, description, title, category, condition, price, is_sold
                FROM listings
                WHERE is_sold = 0
                """
            ).fetchall()
    return [dict(row) for row in rows]


def get_listing_by_id(
    listing_id: int,
    db_path: Optional[str] = None,
) -> Optional[dict]:
    """依編號查詢單筆刊登。"""
    with closing(_connect(db_path)) as conn:
        row = conn.execute(
            """
            SELECT id, description, title, category, condition, price, is_sold
            FROM listings
            WHERE id = ?
            """,
            (listing_id,),
        ).fetchone()
    return dict(row) if row else None


def mark_listing_sold(
    listing_id: int,
    db_path: Optional[str] = None,
) -> None:
    """將指定編號的刊登標記為已售出。"""
    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            UPDATE listings
            SET is_sold = 1
            WHERE id = ?
            """,
            (listing_id,),
        )
        conn.commit()

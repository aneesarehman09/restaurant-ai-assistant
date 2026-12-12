
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "restaurant.db"


def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS customer_sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS pending_orders (
                session_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                item_id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id)
                REFERENCES customer_sessions(session_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_session(session_id):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT OR IGNORE INTO customer_sessions (session_id)
            VALUES (?)
            """,
            (session_id,)
        )

        connection.commit()

    finally:
        connection.close()


def save_message(session_id, role, content):
    save_session(session_id)

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO conversation_history (
                session_id,
                role,
                content
            )
            VALUES (?, ?, ?)
            """,
            (session_id, role, content)
        )

        connection.commit()

    finally:
        connection.close()


def get_chat_history(session_id):
    connection = get_connection()

    try:
        results = connection.execute(
            """
            SELECT role, content
            FROM conversation_history
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,)
        ).fetchall()

        return [
            {
                "role": row["role"],
                "content": row["content"]
            }
            for row in results
        ]

    finally:
        connection.close()


def save_pending_order(session_id, order):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT OR REPLACE INTO pending_orders (
                session_id,
                customer_name,
                customer_phone,
                item_id,
                item_name,
                quantity,
                unit_price,
                total_price
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                order["customer_name"],
                order["customer_phone"],
                order["item_id"],
                order["item_name"],
                order["quantity"],
                order["unit_price"],
                order["total_price"]
            )
        )

        connection.commit()

    finally:
        connection.close()


def get_pending_order(session_id):
    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT * FROM pending_orders
            WHERE session_id = ?
            """,
            (session_id,)
        ).fetchone()

        return dict(result) if result else None

    finally:
        connection.close()


def delete_pending_order(session_id):
    connection = get_connection()

    try:
        connection.execute(
            """
            DELETE FROM pending_orders
            WHERE session_id = ?
            """,
            (session_id,)
        )

        connection.commit()

    finally:
        connection.close()


initialize_database()


if __name__ == "__main__":
    print("Database functions are ready!")
    print("Database location:", DATABASE_PATH)

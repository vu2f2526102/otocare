import os
import sqlite3

from flask import g

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "database.db")


def get_db():
    # Return SQLite connection with row_factory set to Row (dict-like)
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    # Close database connection at end of request
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    # Create all tables from schema.sql
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with open("schema.sql", "r") as f:
        schema = f.read()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(schema)
    conn.commit()
    conn.close()
    print("Database initialized successfully.")


def init_app(app):
    # Register teardown to close DB connection
    app.teardown_appcontext(close_db)

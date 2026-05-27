import sqlite3

DB_NAME = "campus_safety.db"


# ==============================
# GET CONNECTION
# ==============================
def get_connection():
    try:
        conn = sqlite3.connect(DB_NAME, check_same_thread=False)
        conn.row_factory = sqlite3.Row  # 🔥 access columns by name
        return conn
    except Exception as e:
        print("❌ DB Connection Error:", e)
        return None


# ==============================
# INITIALIZE DATABASE
# ==============================
def init_db():
    conn = get_connection()

    if conn is None:
        print("❌ Failed to initialize DB")
        return

    try:
        cursor = conn.cursor()

        # ==============================
        # CROWD LOGS TABLE
        # ==============================
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS crowd_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                people_count INTEGER
            )
        """)

        # ==============================
        # ALERTS TABLE
        # ==============================
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT
            )
        """)

        conn.commit()
        print("✅ Database initialized successfully")

    except Exception as e:
        print("❌ DB Initialization Error:", e)

    finally:
        conn.close()


# ==============================
# OPTIONAL: CLEAR TABLES (FOR TESTING)
# ==============================
def clear_tables():
    conn = get_connection()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("DELETE FROM crowd_logs")
        cursor.execute("DELETE FROM alerts")

        conn.commit()
        print("🧹 Tables cleared")

    except Exception as e:
        print("❌ Clear DB Error:", e)

    finally:
        conn.close()
"""Database layer: Supabase (hosted PostgreSQL) with a local SQLite fallback.

IMPORTANT - what is stored:
    file name, operation, algorithm, file size, status, short note, timestamps,
    and security events.
What is NEVER stored:
    passwords, encryption keys, salts, or file contents.

If Supabase is not configured (or unreachable) the app keeps working using a
small local SQLite file, so the demo never breaks. The UI shows which backend
is active.
"""
import sqlite3
from datetime import datetime, timezone

from core.config import LOCAL_DB_PATH, SUPABASE_KEY, SUPABASE_URL

OPS_TABLE = "file_operations"
LOG_TABLE = "security_logs"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class _LocalStore:
    """Tiny SQLite store with the same two tables as Supabase."""

    def __init__(self, path):
        self.path = path
        with self._conn() as c:
            c.execute(f"""CREATE TABLE IF NOT EXISTS {OPS_TABLE} (
                id INTEGER PRIMARY KEY AUTOINCREMENT, file_name TEXT, operation TEXT,
                algorithm TEXT, file_size INTEGER, status TEXT, details TEXT,
                created_at TEXT)""")
            c.execute(f"""CREATE TABLE IF NOT EXISTS {LOG_TABLE} (
                id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT, severity TEXT,
                message TEXT, created_at TEXT)""")

    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def insert(self, table, row):
        cols = ", ".join(row)
        marks = ", ".join("?" for _ in row)
        with self._conn() as c:
            c.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(row.values()))

    def select(self, table, limit):
        with self._conn() as c:
            cur = c.execute(f"SELECT * FROM {table} ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(r) for r in cur.fetchall()]


class Database:
    def __init__(self):
        self.mode = "local"
        self.error = None
        self._client = None
        self._local = _LocalStore(LOCAL_DB_PATH)
        self._connect_supabase()

    # ------------------------------------------------------------------ setup
    def _connect_supabase(self):
        if not (SUPABASE_URL and SUPABASE_KEY):
            self.error = "Supabase keys not set - using local storage."
            return
        try:
            from supabase import create_client
            client = create_client(SUPABASE_URL, SUPABASE_KEY)
            client.table(OPS_TABLE).select("id").limit(1).execute()   # connectivity test
            self._client = client
            self.mode = "supabase"
            self.error = None
        except Exception as exc:                     # noqa: BLE001 - show any problem
            self.error = f"Supabase unavailable ({str(exc)[:80]}) - using local storage."

    @property
    def mode_label(self) -> str:
        return "Supabase (cloud)" if self.mode == "supabase" else "Local (offline)"

    # --------------------------------------------------------------- low level
    def _insert(self, table, row):
        if self._client:
            try:
                self._client.table(table).insert(row).execute()
                return
            except Exception as exc:                 # noqa: BLE001
                self.error = f"Cloud write failed: {str(exc)[:80]}"
        self._local.insert(table, {**row, "created_at": _now()})

    def _select(self, table, limit):
        if self._client:
            try:
                res = (self._client.table(table).select("*")
                       .order("created_at", desc=True).limit(limit).execute())
                return res.data or []
            except Exception as exc:                 # noqa: BLE001
                self.error = f"Cloud read failed: {str(exc)[:80]}"
        return self._local.select(table, limit)

    # ------------------------------------------------------------------ public
    def log_operation(self, file_name, operation, algorithm, file_size, status, details=""):
        """operation: LOCK | UNLOCK | COMPARE   status: SUCCESS | FAILED"""
        self._insert(OPS_TABLE, {
            "file_name": file_name, "operation": operation, "algorithm": algorithm,
            "file_size": int(file_size or 0), "status": status, "details": details[:200],
        })

    def log_security(self, event_type, severity, message):
        """severity: INFO | WARNING | CRITICAL"""
        self._insert(LOG_TABLE, {
            "event_type": event_type, "severity": severity, "message": message[:300],
        })

    def get_operations(self, limit=200):
        return self._select(OPS_TABLE, limit)

    def get_security_logs(self, limit=200):
        return self._select(LOG_TABLE, limit)

    def stats(self):
        ops = self.get_operations(1000)
        return {
            "total": len(ops),
            "locked": sum(1 for o in ops if o["operation"] == "LOCK" and o["status"] == "SUCCESS"),
            "unlocked": sum(1 for o in ops if o["operation"] == "UNLOCK" and o["status"] == "SUCCESS"),
            "failed": sum(1 for o in ops if o["status"] == "FAILED"),
            "recent": ops[:6],
        }

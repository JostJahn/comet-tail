"""Fair, cross-process admission for ASTAP on Windows.

All participants must use the same database and stable application IDs. The
existing solver mutex and Windows job still own process exclusion and cleanup.
Only queue metadata is stored here. No image paths or command lines are kept.
"""

import contextlib
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import sqlite3
import time


SCHEMA = """
CREATE TABLE IF NOT EXISTS request (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app TEXT NOT NULL,
    pid INTEGER NOT NULL,
    created INTEGER NOT NULL,
    active INTEGER NOT NULL DEFAULT 0
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active ON request(active) WHERE active = 1;
CREATE TABLE IF NOT EXISTS last_turn (
    app TEXT PRIMARY KEY,
    turn INTEGER NOT NULL
);
"""


class ProcessIdentity:
    """Distinguish a live Windows process from reuse of its numeric PID."""

    def __init__(self):
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        self.kernel.OpenProcess.restype = wintypes.HANDLE
        self.kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        self.kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        self.kernel.WaitForSingleObject.restype = wintypes.DWORD
        self.kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [
            ctypes.POINTER(wintypes.FILETIME)
        ] * 4
        self.kernel.GetProcessTimes.restype = wintypes.BOOL

    def created(self, pid):
        handle = self.kernel.OpenProcess(0x101000, False, pid)
        if not handle:
            error = ctypes.get_last_error()
            if error == 87:
                return None
            if error == 5:
                # A protected process is unknown. Never evict on access denied.
                return -1
            raise ctypes.WinError(error)
        try:
            status = self.kernel.WaitForSingleObject(handle, 0)
            if status == 0:
                return None
            if status != 258:
                raise ctypes.WinError(ctypes.get_last_error())
            created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
            if not self.kernel.GetProcessTimes(
                handle, ctypes.byref(created), ctypes.byref(exited),
                ctypes.byref(kernel), ctypes.byref(user),
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            return (created.dwHighDateTime << 32) | created.dwLowDateTime
        finally:
            self.kernel.CloseHandle(handle)


def database_path():
    return Path(os.environ["ProgramData"]) / "AmrumSoftware" / "ASTAP" / "queue-v1.sqlite3"


def claim(connection, ticket, identity):
    # A short write transaction covers pruning, selection and the grant. An
    # interrupted write is rolled back by SQLite when the process exits.
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        for pid, created in connection.execute("SELECT DISTINCT pid, created FROM request"):
            live = identity.created(pid)
            if live not in (created, -1):
                connection.execute("DELETE FROM request WHERE pid=? AND created=?", (pid, created))

        if connection.execute("SELECT 1 FROM request WHERE active=1").fetchone():
            return False
        next_request = connection.execute(
            """
            SELECT request.id, request.app
            FROM request LEFT JOIN last_turn ON request.app=last_turn.app
            ORDER BY COALESCE(last_turn.turn, 0), request.id
            LIMIT 1
            """
        ).fetchone()
        if next_request is None or next_request[0] != ticket:
            return False

        # Give the least recently served waiting app a turn. Within that app,
        # request IDs preserve submission order. Idle apps never reserve turns.
        connection.execute("UPDATE request SET active=1 WHERE id=?", (ticket,))
        connection.execute(
            """
            INSERT OR REPLACE INTO last_turn(app, turn)
            SELECT ?, COALESCE(MAX(turn), 0) + 1 FROM last_turn
            """,
            (next_request[1],),
        )
        return True


@contextlib.contextmanager
def solver_turn(app, check_cancel=None):
    """Wait for one solve turn and relinquish it after process-tree cleanup."""
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    identity = ProcessIdentity()
    pid = os.getpid()
    created = identity.created(pid)
    if created is None or created < 0:
        raise RuntimeError("Cannot identify the ASTAP requesting process")

    with contextlib.closing(sqlite3.connect(path, timeout=5)) as connection:
        connection.executescript(SCHEMA)
        if check_cancel is not None:
            check_cancel()
        with connection:
            ticket = connection.execute(
                "INSERT INTO request(app, pid, created) VALUES (?, ?, ?)",
                (app, pid, created),
            ).lastrowid

        try:
            while True:
                if check_cancel is not None:
                    check_cancel()
                if claim(connection, ticket, identity):
                    break
                time.sleep(0.15)
            if check_cancel is not None:
                check_cancel()
            yield
        finally:
            with connection:
                connection.execute("DELETE FROM request WHERE id=?", (ticket,))


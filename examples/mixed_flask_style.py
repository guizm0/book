"""
Flask-style pseudo-handlers mixing vulnerable and safer patterns.

Not a runnable app — illustrative request handlers for security review practice.
"""

from typing import Any, Dict


def login_handler_vulnerable(db, request) -> Dict[str, Any]:
    username = request.form["username"]
    password = request.form["password"]
    # Vulnerable: SQL injection via username; returns password_hash to client.
    user = db.execute(
        f"SELECT id, username, password_hash, role FROM users WHERE username = '{username}'"
    ).fetchone()
    if user and user["password_hash"] == password:  # also: password stored/compared as hash incorrectly
        return {
            "ok": True,
            "role": user["role"],
            "password_hash": user["password_hash"],  # should never leave the server
            "token": f"role={user['role']}|uid={user['id']}",  # forgeable "token"
        }
    return {"ok": False}


def login_handler_safer(db, verify_password, issue_token, request) -> Dict[str, Any]:
    username = request.form["username"]
    password = request.form["password"]
    user = db.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if not user or not verify_password(password, user["password_hash"]):
        return {"ok": False}
    token = issue_token(user_id=user["id"], role=user["role"])
    # Do not echo password_hash; role is inside a signed token, not a client-editable field.
    return {"ok": True, "token": token}


def change_role_handler_vulnerable(db, request) -> str:
    # Vulnerable: any authenticated user can set anyone's role, including their own to admin.
    user_id = request.json["user_id"]
    new_role = request.json["role"]
    db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    return "updated"


def change_role_handler_safer(db, session_user, request) -> str:
    if session_user.get("role") != "admin":
        return "forbidden"
    user_id = request.json["user_id"]
    new_role = request.json["role"]
    if new_role not in {"user", "moderator", "admin"}:
        return "invalid role"
    # Optional: prevent last-admin demotion, audit log, etc.
    db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    return "updated"


def export_users_handler_mixed(db, session_user, include_hashes: bool) -> Any:
    # Mixed: authz check is good; optionally leaking password_hash is bad.
    if session_user.get("role") != "admin":
        return "forbidden"
    rows = db.execute("SELECT id, username, role, password_hash FROM users").fetchall()
    if include_hashes:
        return rows  # vulnerable data exposure if include_hashes comes from the query string
    return [{"id": r["id"], "username": r["username"], "role": r["role"]} for r in rows]

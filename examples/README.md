# Security example snippets (training)

Python fragments that **may or may not** contain security issues. Use them for code review practice, SAST demos, or teaching — not as production code.

| File | Themes |
|------|--------|
| `auth_password_hash.py` | Weak hashing, salted KDF, SQL around `password_hash` |
| `role_access_control.py` | Client-supplied `role`, mass assignment, header trust |
| `api_and_database.py` | Hardcoded secrets, HTTP APIs, tenant/`role` SQL |
| `mixed_flask_style.py` | Login handlers, role changes, hash leakage |

Comments above each function mark likely-vulnerable vs safer patterns. Safer examples are still simplified.

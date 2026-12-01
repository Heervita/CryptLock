"""Small helper functions shared by the UI."""
import os
from datetime import datetime


def human_size(num_bytes) -> str:
    """12345 -> '12.1 KB'."""
    size = float(num_bytes or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def fmt_time(iso_string) -> str:
    """Turn an ISO timestamp (UTC) into a friendly local time string."""
    if not iso_string:
        return "-"
    try:
        text = str(iso_string).replace("Z", "+00:00")
        # Some servers return 5-digit fractions which older Pythons dislike.
        if "." in text:
            head, rest = text.split(".", 1)
            digits = ""
            for ch in rest:
                if ch.isdigit():
                    digits += ch
                else:
                    break
            tail = rest[len(digits):]
            text = f"{head}.{digits.ljust(6, '0')[:6]}{tail}"
        return datetime.fromisoformat(text).astimezone().strftime("%d %b %Y, %H:%M:%S")
    except (ValueError, TypeError):
        return str(iso_string)[:19]


def file_name_only(path: str) -> str:
    return os.path.basename(path)


def password_strength(password: str):
    """Return (score 0..1, label, kind) where kind is 'weak'|'ok'|'strong'."""
    if not password:
        return 0.0, "Enter a password", "weak"
    score = 0
    score += min(len(password), 16) / 16 * 50
    classes = sum([
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(not c.isalnum() for c in password),
    ])
    score += classes * 12.5
    score = max(0.05, min(score / 100, 1.0))
    if score < 0.45:
        return score, "Weak", "weak"
    if score < 0.75:
        return score, "Good", "ok"
    return score, "Strong", "strong"

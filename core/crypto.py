"""AES-256 file locking with password-based key derivation.

How it works (the short version for your viva):

1. The user's password is stretched into a 256-bit key with PBKDF2-HMAC-SHA256
   (600,000 iterations + a random 16-byte salt). Same password + same salt
   always gives the same key, so the same password can unlock the file.
2. The file is encrypted with AES-256 in GCM mode. GCM is an *authenticated*
   mode: it produces a 16-byte tag, so a wrong password or a tampered file is
   detected instead of producing garbage.
3. The output ".locked" file layout is:

       | MAGIC (8) | SALT (16) | NONCE (12) | CIPHERTEXT (n) | TAG (16) |

   The salt and nonce are not secret, they only need to be unique/random.
   The password and key are NEVER written to disk.
"""
import os

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes

from core.config import (KEY_SIZE, LOCKED_EXT, NONCE_SIZE, PBKDF2_ITERATIONS,
                         SALT_SIZE, TAG_SIZE)

MAGIC = b"CRYPTLK1"
HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE


class CryptoError(Exception):
    """Base class for all locker errors (safe to show to the user)."""


class WrongPasswordError(CryptoError):
    """Password is wrong OR the file was modified."""


class NotLockedFileError(CryptoError):
    """The chosen file was not created by CRYPTLOCK."""


def derive_key(password: str, salt: bytes) -> bytes:
    """Password -> 32-byte AES key using PBKDF2-HMAC-SHA256."""
    return PBKDF2(password.encode("utf-8"), salt, dkLen=KEY_SIZE,
                  count=PBKDF2_ITERATIONS, hmac_hash_module=SHA256)


def _unique_path(path: str) -> str:
    """If 'path' exists, return 'name (1).ext', 'name (2).ext', ..."""
    if not os.path.exists(path):
        return path
    root, ext = os.path.splitext(path)
    counter = 1
    while os.path.exists(f"{root} ({counter}){ext}"):
        counter += 1
    return f"{root} ({counter}){ext}"


def lock_file(src_path: str, password: str) -> str:
    """Encrypt src_path -> '<src_path>.locked'. Returns the new file path."""
    if not os.path.isfile(src_path):
        raise CryptoError("The selected file does not exist.")

    with open(src_path, "rb") as f:
        plaintext = f.read()

    salt = get_random_bytes(SALT_SIZE)
    nonce = get_random_bytes(NONCE_SIZE)
    key = derive_key(password, salt)

    header = MAGIC + salt + nonce
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(header)                       # header is authenticated too
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)

    out_path = _unique_path(src_path + LOCKED_EXT)
    with open(out_path, "wb") as f:
        f.write(header + ciphertext + tag)
    return out_path


def unlock_file(src_path: str, password: str) -> str:
    """Decrypt a '.locked' file. Returns the path of the restored file."""
    if not os.path.isfile(src_path):
        raise CryptoError("The selected file does not exist.")

    with open(src_path, "rb") as f:
        blob = f.read()

    if len(blob) < HEADER_SIZE + TAG_SIZE or not blob.startswith(MAGIC):
        raise NotLockedFileError("This is not a CRYPTLOCK file.")

    header = blob[:HEADER_SIZE]
    salt = header[len(MAGIC):len(MAGIC) + SALT_SIZE]
    nonce = header[len(MAGIC) + SALT_SIZE:]
    ciphertext = blob[HEADER_SIZE:-TAG_SIZE]
    tag = blob[-TAG_SIZE:]

    key = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(header)
    try:
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    except ValueError:
        raise WrongPasswordError("Wrong password, or the file has been tampered with.")

    if src_path.endswith(LOCKED_EXT):
        out_path = src_path[: -len(LOCKED_EXT)]
    else:
        out_path = src_path + ".unlocked"
    out_path = _unique_path(out_path)

    with open(out_path, "wb") as f:
        f.write(plaintext)
    return out_path

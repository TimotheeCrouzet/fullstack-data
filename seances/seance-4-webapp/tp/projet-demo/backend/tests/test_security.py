import hashlib

import pytest

from app.core.security import ALGORITHM, ITERATIONS, SALT_BYTES, hash_password, verify_password


def test_hash_password_uses_a_random_salt() -> None:
    assert hash_password("mot-de-passe") != hash_password("mot-de-passe")


def test_verify_password_accepts_the_right_password_only() -> None:
    stored = hash_password("mot-de-passe")

    assert verify_password("mot-de-passe", stored)
    assert not verify_password("mauvais-mot-de-passe", stored)


@pytest.mark.parametrize(
    "stored",
    [
        "x",
        "pbkdf2_sha256$not-a-number$00112233445566778899aabbccddeeff$00",
        "pbkdf2_sha256$0$00112233445566778899aabbccddeeff$" + "00" * 32,
        "pbkdf2_sha256$1$00$" + "00" * 32,
        "pbkdf2_sha256$1$00112233445566778899aabbccddeeff$00",
        "unknown$1$00112233445566778899aabbccddeeff$" + "00" * 32,
    ],
)
def test_verify_password_refuses_malformed_hashes(stored: str) -> None:
    assert not verify_password("mot-de-passe", stored)


def test_verify_password_uses_iterations_from_stored_hash() -> None:
    password = "mot-de-passe"
    salt = b"0123456789abcdef"
    iterations = 1_000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    stored = f"{ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"

    assert ITERATIONS != iterations
    assert verify_password(password, stored)

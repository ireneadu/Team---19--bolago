from app.core import crypto


def test_normalize_ghana_numbers():
    assert crypto.normalize_phone("024 123 4567") == "+233241234567"
    assert crypto.normalize_phone("233241234567") == "+233241234567"
    assert crypto.normalize_phone("+233241234567") == "+233241234567"


def test_encrypt_round_trip():
    token = crypto.encrypt("+233241234567")
    assert token != "+233241234567"
    assert crypto.decrypt(token) == "+233241234567"


def test_phone_hash_is_stable():
    assert crypto.hash_phone("+233241234567") == crypto.hash_phone("+233241234567")

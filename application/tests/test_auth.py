from auth import hash_password, verify_password

def test_password_hash():
    encoded = hash_password("test-password-123")
    assert verify_password("test-password-123", encoded)
    assert not verify_password("wrong", encoded)

from cpa.security import hash_password, verify_password


def test_hash_password_produce_different_hashes_for_same_input() -> None:
    """hash_password produces different hashes for the same input."""
    # -------Arrange-------
    password = "geheim123"

    #------Act-------
    hashed_password1 = hash_password(password)
    hashed_password2 = hash_password(password)

    #------Assert-------
    assert hashed_password1 != hashed_password2

def test_verify_password_correct() -> None:
    """verify_password returns True for correct password."""
    # -------Arrange-------
    password = "geheim123"
    hashed_password = hash_password(password)

    #------Act-------
    result = verify_password(password, hashed_password)

    #------Assert-------
    assert result is True

def test_verify_password_incorrect() -> None:
    """verify_password returns False for incorrect password."""
    # -------Arrange-------
    password = "geheim123"
    wrong_password = "falsch456"
    hashed_password = hash_password(password)

    #------Act-------
    result_true = verify_password(password, hashed_password)
    result_false = verify_password(wrong_password, hashed_password)

    #------Assert-------
    assert result_true is True
    assert result_false  is False
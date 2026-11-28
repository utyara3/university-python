import pytest
from third import validate_password


@pytest.mark.parametrize(
    "pwd",
    [
        "Password1",
        "Abcdefg1",
        "A1bcdefg",
        "My Pass1",
        "Hello@World67",
        "AAAAAAAA1",
    ],
)
def test_valid(pwd):
    assert validate_password(pwd) is True


@pytest.mark.parametrize(
    "pwd",
    [
        "",
        "Ab1",
        "Password",
        "password1",
    ],
)
def test_invalid_common(pwd):
    assert validate_password(pwd) is False


@pytest.mark.parametrize("pwd", ["Abcdef1", "A1b2c3d"])
def test_too_short(pwd):
    assert validate_password(pwd) is False


def test_boundary_length_8():
    assert validate_password("Abcdefg1") is True


@pytest.mark.parametrize("pwd", ["Passwordd", "NoDigitsHere", "ABCDEFGH"])
def test_no_digit(pwd):
    assert validate_password(pwd) is False


@pytest.mark.parametrize("pwd", ["password1", "nouppercase1", "12345678"])
def test_no_uppercase(pwd):
    assert validate_password(pwd) is False


@pytest.mark.parametrize("bad", [None, 123, 12.5, [], {}, (), True])
def test_type_error(bad):
    with pytest.raises(TypeError):
        validate_password(bad)

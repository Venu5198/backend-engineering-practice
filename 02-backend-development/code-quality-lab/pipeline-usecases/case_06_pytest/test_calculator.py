def add(a: int, b: int) -> int:
    return a + b


def test_add_passes() -> None:
    assert add(2, 3) == 5


def test_add_intentional_failure() -> None:
    # Intentional bug expectation so pytest gate fails
    assert add(2, 2) == 5

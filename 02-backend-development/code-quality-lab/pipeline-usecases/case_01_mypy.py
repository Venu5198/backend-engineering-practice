def add(input1: int, input2: int) -> int:
    return input1 + input2


print(add(23, 34))
print(add(45, "India"))  # Intentional mypy error: str passed where int is expected

# Example 1: Basic tuple unpacking

employee = ("Venu", "Backend Developer", 3)

name, role, experience = employee

print("Employee Name:", name)
print("Role:", role)
print("Experience:", experience)


# Example 2: Unpacking multiple values

payment = ("PAY001", 5000, "SUCCESS")

payment_id, amount, status = payment

print("\nPayment ID:", payment_id)
print("Amount:", amount)
print("Status:", status)


# Example 3: Using * to collect remaining values

numbers = (10, 20, 30, 40, 50)

first, second, *remaining = numbers

print("\nFirst:", first)
print("Second:", second)
print("Remaining:", remaining)


# Example 4: Swapping variables

a = 100
b = 200

a, b = b, a

print("\nA:", a)
print("B:", b)
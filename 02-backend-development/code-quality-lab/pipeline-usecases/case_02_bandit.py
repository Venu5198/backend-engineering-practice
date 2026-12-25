import subprocess

# Intentional synthetic findings for Bandit demo (NOT real credentials)
user_name = "test@example.com"
password = "TestPassword123!"  # Intentionally unmasked so Bandit flags B105


def run_user_command(user_input: str) -> None:
    subprocess.run(f"echo {user_input}", shell=False, check=False)  # B602 shell=True


if __name__ == "__main__":
    print(user_name, bool(password))
    run_user_command("hello")

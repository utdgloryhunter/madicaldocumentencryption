from encryption.abe_client import ABEClient


def main() -> None:
    client = ABEClient()
    if not client.health():
        print("ABE service not reachable at http://localhost:8080")
        return

    client.setup()

    attrs_doctor = ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    key = client.keygen(attrs_doctor)

    policy = "(Role:Doctor AND Department:Cardiology) OR Role:Admin"
    message = "Sensitive cardiology report"
    ct = client.encrypt(message, policy)

    pt = client.decrypt(ct, key)
    print("Decryption:", "SUCCESS" if pt == message else "FAILED", "->", pt)


if __name__ == "__main__":
    main()


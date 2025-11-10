from encryption.he_wrapper import HECrypto


def main():
    """Demo: Homomorphic Encryption with Paillier."""
    print("=== Homomorphic Encryption Demo ===\n")
    
    # Initialize HE system
    he = HECrypto()
    
    # Example 1: Encrypt and add
    print("\n--- Example 1: Encrypted Addition ---")
    encrypted_a = he.encrypt_int(10)
    encrypted_b = he.encrypt_int(25)
    
    encrypted_sum = he.add(encrypted_a, encrypted_b)
    
    decrypted_sum = he.decrypt(encrypted_sum)
    print(f"Result: {decrypted_sum} (should be 35)")
    
    # Example 2: Encrypted scalar multiplication
    print("\n--- Example 2: Encrypted Scalar Multiplication ---")
    encrypted_value = he.encrypt_float(15.5)
    encrypted_product = he.multiply(encrypted_value, 3.0)
    
    decrypted_product = he.decrypt(encrypted_product)
    print(f"Result: {decrypted_product} (should be 46.5)")
    
    # Example 3: Sum encrypted list
    print("\n--- Example 3: Sum Encrypted List ---")
    values = [100, 200, 300, 150, 250]
    encrypted_values = [he.encrypt_int(v) for v in values]
    
    encrypted_total = he.sum_encrypted_list(encrypted_values)
    decrypted_total = he.decrypt(encrypted_total)
    
    print(f"Values: {values}")
    print(f"Encrypted sum: {decrypted_total} (should be {sum(values)})")
    
    # Example 4: Serialization
    print("\n--- Example 4: Serialization ---")
    encrypted = he.encrypt_int(42)
    serialized = he.serialize_encrypted(encrypted)
    print(f"Serialized: {serialized}")
    
    deserialized = he.deserialize_encrypted(serialized)
    decrypted = he.decrypt(deserialized)
    print(f"Deserialized and decrypted: {decrypted}")
    
    print("\n✓ All HE operations completed successfully!")


if __name__ == "__main__":
    main()



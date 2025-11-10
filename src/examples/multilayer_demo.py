from encryption.multilayer import MultiLayerEncryption


def main():
    """Demo: Multi-layer encryption (ABE + HE) for hospital documents."""
    print("=== Multi-Layer Encryption Demo (ABE + HE) ===\n")
    
    # Initialize system
    mle = MultiLayerEncryption()
    
    # Example: Encrypt patient data with ABE (access) + HE (computation)
    print("\n--- Example: Encrypt Patient Report ---")
    document = "Patient: Jane Doe\nBlood Pressure: 120/80\nHeart Rate: 72"
    policy = "(Role:Doctor AND Department:Cardiology) OR Role:Admin"
    vital_signs = [120, 80, 72]  # SBP, DBP, HR
    
    encrypted_doc = mle.encrypt_document(
        document_content=document,
        policy=policy,
        numerical_data=vital_signs
    )
    
    # Example: Authorized user decrypts
    print("\n--- Authorized User Decrypts ---")
    authorized_attrs = ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    result = mle.decrypt_document(encrypted_doc, authorized_attrs)
    
    if result:
        content, numerical = result
        print(f"Decrypted content: {content[:50]}...")
        print(f"Decrypted vitals: {numerical}")
    
    # Example: Unauthorized user tries
    print("\n--- Unauthorized User Attempts ---")
    unauthorized_attrs = ["Role:Nurse", "Department:Emergency"]
    result2 = mle.decrypt_document(encrypted_doc, unauthorized_attrs)
    
    if result2 is None:
        print("Access denied (as expected)")
    
    # Example: Compute statistics on encrypted data
    print("\n--- Privacy-Preserving Statistics ---")
    patient1 = {
        'document': "Patient 1: BP 120/80, HR 72",
        'vitals': [120, 80, 72]
    }
    patient2 = {
        'document': "Patient 2: BP 130/85, HR 68",
        'vitals': [130, 85, 68]
    }
    patient3 = {
        'document': "Patient 3: BP 125/82, HR 70",
        'vitals': [125, 82, 70]
    }
    
    # Encrypt all patients
    encrypted_patients = []
    for i, p in enumerate([patient1, patient2, patient3], 1):
        enc = mle.encrypt_document(
            document_content=p['document'],
            policy="Role:Doctor",
            numerical_data=p['vitals']
        )
        encrypted_patients.append(enc)
    
    # Compute average systolic BP across ALL patients WITHOUT decrypting individuals
    print("\nComputing average systolic BP on encrypted data...")
    
    # Extract just the first value (SBP) from each patient's HE data
    sbp_encrypted = [enc['he_encrypted_data'][0] for enc in encrypted_patients]
    avg_sbp = mle.he.decrypt(mle.he.multiply(
        mle.he.sum_encrypted_list(sbp_encrypted),
        1.0 / len(sbp_encrypted)
    ))
    
    print(f"Average Systolic BP: {avg_sbp} (computed on encrypted data)")
    print(f"Expected: {(120 + 130 + 125) / 3}")
    
    print("\n✓ Multi-layer encryption demo completed successfully!")


if __name__ == "__main__":
    main()



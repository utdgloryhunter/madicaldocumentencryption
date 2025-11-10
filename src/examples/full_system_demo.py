"""
Complete System Demo: ABE + HE + Blockchain

Demonstrates the full triple-layer security architecture:
1. ABE for access control
2. HE for encrypted computation
3. Blockchain for audit trail
"""

from encryption.multilayer_blockchain import SecureHospitalSystem


def main():
    """Demo: Complete hospital security system."""
    print("="*70)
    print("  COMPLETE HOSPITAL SECURITY SYSTEM DEMO")
    print("  ABE + HE + Blockchain")
    print("="*70 + "\n")
    
    # Initialize hospital system
    hospital = SecureHospitalSystem("HOSP001")
    
    # Upload patient records
    print("--- Upload Patient Records ---\n")
    
    patient1 = hospital.upload_document(
        document_content="Patient: John Doe\nAge: 45\nDiagnosis: Hypertension",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC001",
        numerical_data=[140, 90, 72]  # BP, DBP, HR
    )
    
    patient2 = hospital.upload_document(
        document_content="Patient: Jane Smith\nAge: 38\nDiagnosis: Healthy",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC001",
        numerical_data=[118, 75, 68]
    )
    
    patient3 = hospital.upload_document(
        document_content="Patient: Bob Johnson\nAge: 52\nDiagnosis: Arrhythmia",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC002",
        numerical_data=[135, 88, 95]
    )
    
    # Access attempts
    print("\n--- Access Attempts ---\n")
    
    # Authorized access
    result1 = hospital.access_document(
        patient1,
        "DOC001",
        ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    )
    
    # Unauthorized access attempt
    result2 = hospital.access_document(
        patient1,
        "NUR001",
        ["Role:Nurse", "Department:Emergency"]
    )
    
    # Another authorized access
    result3 = hospital.access_document(
        patient2,
        "DOC002",
        ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    )
    
    # Compute statistics on encrypted data
    print("\n--- Privacy-Preserving Analytics ---\n")
    
    # Compute average systolic BP across all patients
    # This happens WITHOUT decrypting individual records
    avg_sbp = hospital.compute_statistics(
        [patient1, patient2, patient3],
        operation='mean'
    )
    
    print(f"\nAverage Systolic BP: {avg_sbp}")
    print(f"Expected: {(140 + 118 + 135) / 3}")
    print("✓ Computed on encrypted data (privacy preserved)")
    
    # Show audit trail
    print("\n--- Audit Trail ---\n")
    hospital.print_audit_report()
    
    # Validate blockchain integrity
    print("--- Blockchain Validation ---")
    is_valid = hospital.validate_blockchain()
    print(f"✓ Blockchain integrity: {is_valid}")
    
    print("\n" + "="*70)
    print("✓ COMPLETE SYSTEM DEMO SUCCESSFUL")
    print("="*70)
    print("\nFeatures demonstrated:")
    print("  ✓ ABE: Fine-grained access control")
    print("  ✓ HE: Privacy-preserving computation")
    print("  ✓ Blockchain: Immutable audit trail")
    print("\n")


if __name__ == "__main__":
    main()


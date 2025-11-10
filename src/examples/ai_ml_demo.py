"""
AI/ML on Encrypted Data Demo

Demonstrates privacy-preserving machine learning on encrypted medical data.
"""

from encryption.complete_secure_system import CompleteSecureSystem


def main():
    """Demo: AI-powered secure hospital system."""
    print("="*70)
    print("  AI-POWERED HOSPITAL SECURITY SYSTEM DEMO")
    print("  ABE + HE + Blockchain + AI/ML")
    print("="*70 + "\n")
    
    # Initialize complete system
    hospital = CompleteSecureSystem("HOSP001")
    
    # Upload patient records with AI analysis
    print("--- Upload Patient Records with AI Analysis ---\n")
    
    patient1 = hospital.upload_patient_record(
        document_content="Patient: John Doe\nAge: 45\nDiagnosis: Hypertension",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC001",
        vitals={
            'age': 45,
            'systolic_bp': 145,
            'diastolic_bp': 95,
            'heart_rate': 88,
            'total_cholesterol': 220,
            'hdl_cholesterol': 40
        }
    )
    
    patient2 = hospital.upload_patient_record(
        document_content="Patient: Jane Smith\nAge: 38\nDiagnosis: Healthy",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC001",
        vitals={
            'age': 38,
            'systolic_bp': 118,
            'diastolic_bp': 75,
            'heart_rate': 68,
            'total_cholesterol': 180,
            'hdl_cholesterol': 55
        }
    )
    
    patient3 = hospital.upload_patient_record(
        document_content="Patient: Bob Johnson\nAge: 62\nDiagnosis: Arrhythmia",
        policy="(Role:Doctor AND Department:Cardiology)",
        uploader_id="DOC002",
        vitals={
            'age': 62,
            'systolic_bp': 155,
            'diastolic_bp': 98,
            'heart_rate': 105,
            'total_cholesterol': 260,
            'hdl_cholesterol': 35
        }
    )
    
    # Access records
    print("\n--- Access Records ---\n")
    
    result1 = hospital.access_document(
        patient1,
        "DOC001",
        ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    )
    
    result2 = hospital.access_document(
        patient2,
        "DOC001",
        ["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    )
    
    # AI-powered analysis
    print("\n--- AI Risk Analysis ---\n")
    
    risk1 = hospital.analyze_patient_risk(patient1)
    print(f"Patient 1 Risk: {risk1['interpretation']} (Score: {risk1['risk_score']:.2f})")
    
    risk2 = hospital.analyze_patient_risk(patient2)
    print(f"Patient 2 Risk: {risk2['interpretation']} (Score: {risk2['risk_score']:.2f})")
    
    risk3 = hospital.analyze_patient_risk(patient3)
    print(f"Patient 3 Risk: {risk3['interpretation']} (Score: {risk3['risk_score']:.2f})")
    
    # Population-level analytics
    print("\n--- Population-Level Analytics ---\n")
    
    stats = hospital.compute_population_statistics([patient1, patient2, patient3])
    print("Risk Distribution:")
    for risk_level, count in stats['risk_distribution'].items():
        pct = stats['risk_percentages'][risk_level]
        print(f"  {risk_level.capitalize()}: {count} patients ({pct:.1f}%)")
    
    # Federated learning demo
    print("\n--- Federated Learning Demo ---\n")
    
    other_hospital_models = [
        {'hospital_id': 'HOSP002', 'params': {'type': 'random_forest'}},
        {'hospital_id': 'HOSP003', 'params': {'type': 'random_forest'}}
    ]
    
    federated_model = hospital.federated_learning_round(other_hospital_models)
    
    # Show audit trail
    print("\n--- Audit Trail ---\n")
    hospital.print_audit_report()
    
    # Validate blockchain
    print("--- Blockchain Validation ---")
    is_valid = hospital.validate_blockchain()
    print(f"✓ Blockchain integrity: {is_valid}")
    
    print("\n" + "="*70)
    print("✓ AI-POWERED SYSTEM DEMO SUCCESSFUL")
    print("="*70)
    print("\nFeatures demonstrated:")
    print("  ✓ ABE: Fine-grained access control")
    print("  ✓ HE: Privacy-preserving computation")
    print("  ✓ Blockchain: Immutable audit trail")
    print("  ✓ AI/ML: Disease risk prediction")
    print("  ✓ Federated Learning: Collaborative intelligence")
    print("\n")


if __name__ == "__main__":
    main()



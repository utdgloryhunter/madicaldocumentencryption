"""
Multi-Hospital Network Demo

Demonstrates secure document sharing across multiple hospitals
with different staff roles using ABE access control.
"""

from hospital.network import create_demo_network


def main():
    """Demo: Multi-hospital network with secure document sharing."""
    print("="*70)
    print("  MULTI-HOSPITAL NETWORK DEMO")
    print("  Secure Document Sharing with ABE")
    print("="*70 + "\n")
    
    # Create network
    network = create_demo_network()
    
    # Upload documents at Hospital 1
    print("\n--- Upload Documents at Hospital 1 ---\n")
    
    doc1_id = network.hospitals["HOSP001"].upload_document(
        document_content="""Patient: John Doe
Age: 45
Condition: Acute Myocardial Infarction
Treatment: Emergency surgery required
""",
        policy="(Role:Doctor AND Department:Cardiology) AND Clearance:4",
        uploader_id="DOC001",
        vitals={
            'age': 45,
            'systolic_bp': 150,
            'diastolic_bp': 95,
            'heart_rate': 95
        }
    )
    
    doc2_id = network.hospitals["HOSP001"].upload_document(
        document_content="""Patient: Jane Smith
Age: 38
Condition: Routine checkup
Status: Healthy
""",
        policy="(Role:Doctor OR Role:Nurse) AND Department:Cardiology",
        uploader_id="DOC001",
        vitals={
            'age': 38,
            'systolic_bp': 118,
            'diastolic_bp': 75,
            'heart_rate': 68
        }
    )
    
    # Test access within same hospital
    print("\n--- Test Access Within Hospital 1 ---\n")
    
    # Doctor with correct attributes
    result1 = network.hospitals["HOSP001"].access_document(doc1_id, "DOC001")
    print(f"✓ Dr. Chen (DOC001): {'Access granted' if result1 else 'Access denied'}")
    
    # Nurse with correct attributes (for doc2)
    result2 = network.hospitals["HOSP001"].access_document(doc2_id, "NUR001")
    print(f"✓ Nurse Johnson (NUR001) accessing doc2: {'Access granted' if result2 else 'Access denied'}")
    
    # Nurse trying to access restricted document
    result3 = network.hospitals["HOSP001"].access_document(doc1_id, "NUR001")
    print(f"✗ Nurse Johnson (NUR001) accessing doc1: {'Access granted' if result3 else 'Access denied (correctly)'}")
    
    # Share documents across hospitals
    print("\n--- Share Documents Across Hospitals ---\n")
    
    # Share doc1 from HOSP001 to HOSP002
    network.share_document(
        "HOSP001",
        doc1_id,
        "HOSP002",
        "(Role:Doctor AND Department:Cardiology) AND Clearance:4"
    )
    
    # Share doc2 from HOSP001 to HOSP003
    network.share_document(
        "HOSP001",
        doc2_id,
        "HOSP003",
        "(Role:Doctor OR Role:Nurse)"
    )
    
    # Test cross-hospital access
    print("\n--- Test Cross-Hospital Access ---\n")
    
    # Hospital 2 doctor accessing shared document
    result4 = network.cross_hospital_access("HOSP002", doc1_id, "DOC003")
    print(f"✓ Dr. Lee at HOSP002 accessing shared doc: {'Granted' if result4 else 'Denied'}")
    
    # Hospital 3 doctor accessing shared document
    result5 = network.cross_hospital_access("HOSP003", doc2_id, "DOC005")
    print(f"✓ Dr. Anderson at HOSP003 accessing shared doc: {'Granted' if result5 else 'Denied'}")
    
    # Hospital 2 nurse trying to access restricted shared document
    result6 = network.cross_hospital_access("HOSP002", doc1_id, "NUR002")
    print(f"✗ Nurse Brown at HOSP002 accessing shared doc: {'Granted' if result6 else 'Denied (correctly)'}")
    
    # Network status
    print("\n--- Network Status ---\n")
    
    status = network.get_network_status()
    print(f"Total Hospitals: {status['num_hospitals']}")
    print(f"Total Users: {status['total_users']}")
    print(f"Total Documents: {status['total_documents']}")
    
    print("\nHospital Details:")
    for hosp_id, hosp_info in status['hospitals'].items():
        print(f"  {hosp_id}: {hosp_info['name']}")
        print(f"    - Location: {hosp_info['location']}")
        print(f"    - Staff: {hosp_info['num_users']}")
        print(f"    - Documents: {hosp_info['num_documents']}")
    
    # Audit trails
    print("\n--- Audit Trails ---\n")
    
    trails = network.get_all_audit_trails()
    for hosp_id, events in trails.items():
        print(f"Hospital {hosp_id}: {len(events)} events logged")
    
    print("\n" + "="*70)
    print("✓ MULTI-HOSPITAL NETWORK DEMO SUCCESSFUL")
    print("="*70)
    print("\nFeatures demonstrated:")
    print("  ✓ Multiple hospitals with different departments")
    print("  ✓ Different staff roles (Doctors, Nurses, Admins)")
    print("  ✓ ABE-based document upload")
    print("  ✓ Attribute-based access control")
    print("  ✓ Cross-hospital document sharing")
    print("  ✓ Secure access enforcement")
    print("  ✓ Complete audit trails")
    print("\n")


if __name__ == "__main__":
    main()



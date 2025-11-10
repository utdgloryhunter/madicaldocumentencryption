"""
Hospital Communication System - Main Demo

Demonstrates the ABE-based hospital document management system.
"""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from hospital.system import HospitalSystem


def main():
    """
    Demo: Hospital system with ABE encryption for medical document management.
    """
    print("\n" + "="*60)
    print("  Hospital Communication System with ABE Encryption")
    print("="*60 + "\n")
    
    # Initialize hospital system
    hospital = HospitalSystem("HOSP001", "City General Hospital")
    
    # ========== Register Users ==========
    print("\n" + "="*60)
    print("STEP 1: Register Hospital Users")
    print("="*60)
    
    # Register a cardiologist
    dr_john = hospital.register_user(
        user_id="DOC001",
        name="Dr. John Smith",
        attributes=["Role:Doctor", "Department:Cardiology", "Clearance:4"]
    )
    
    # Register a neurologist
    dr_sarah = hospital.register_user(
        user_id="DOC002",
        name="Dr. Sarah Johnson",
        attributes=["Role:Doctor", "Department:Neurology", "Clearance:4"]
    )
    
    # Register an administrator
    admin = hospital.register_user(
        user_id="ADM001",
        name="Admin User",
        attributes=["Role:Admin", "Clearance:5"]
    )
    
    # Register a nurse
    nurse = hospital.register_user(
        user_id="NUR001",
        name="Nurse Jane Doe",
        attributes=["Role:Nurse", "Department:Emergency", "Clearance:2"]
    )
    
    # ========== Upload Documents ==========
    print("\n" + "="*60)
    print("STEP 2: Upload Medical Documents")
    print("="*60)
    
    # Document 1: Cardiology patient report - only cardiology doctors and admins can access
    doc1_content = """
    Patient: Jane Doe
    Age: 45
    Diagnosis: Atrial Fibrillation
    Vital Signs:
      - Blood Pressure: 140/90
      - Heart Rate: 95 bpm
      - Temperature: 98.6 F
    
    Treatment Plan:
      - Medication: Warfarin
      - Follow-up in 2 weeks
    """
    
    doc1_id = hospital.upload_document(
        content=doc1_content,
        patient_id="PAT001",
        document_type="diagnosis",
        access_policy="(Role:Doctor AND Department:Cardiology) OR Role:Admin",
        uploaded_by="DOC001",
        metadata={"priority": "high", "category": "cardiac"}
    )
    
    # Document 2: Emergency report - all doctors and nurses in emergency
    doc2_content = """
    Patient: Bob Smith
    Age: 32
    Diagnosis: Severe Headache
    Notes:
      - CT scan performed
      - No abnormalities detected
      - Monitoring for 24 hours
    """
    
    doc2_id = hospital.upload_document(
        content=doc2_content,
        patient_id="PAT002",
        document_type="emergency_report",
        access_policy="(Role:Doctor OR Role:Nurse) AND Department:Emergency",
        uploaded_by="DOC002",
        metadata={"emergency": True}
    )
    
    # Document 3: Admin-only document
    doc3_content = """
    Hospital Financial Report - Q4 2024
    Total Revenue: $5.2M
    Operating Costs: $4.1M
    Net Profit: $1.1M
    """
    
    doc3_id = hospital.upload_document(
        content=doc3_content,
        patient_id="N/A",
        document_type="admin_report",
        access_policy="Role:Admin AND Clearance:5",
        uploaded_by="ADM001"
    )
    
    # ========== Access Attempts ==========
    print("\n" + "="*60)
    print("STEP 3: Document Access Attempts")
    print("="*60)
    
    # Test 1: Dr. John (Cardiologist) accessing Cardiology document
    print("\n--- Test 1: Cardiologist accessing Cardiology document ---")
    result1 = hospital.access_document(doc1_id, "DOC001")
    if result1:
        print("\nDecrypted content preview:")
        print(result1[:200] + "..." if len(result1) > 200 else result1)
    
    # Test 2: Dr. Sarah (Neurologist) trying to access Cardiology document
    print("\n--- Test 2: Neurologist trying to access Cardiology document ---")
    result2 = hospital.access_document(doc1_id, "DOC002")
    
    # Test 3: Admin accessing any document
    print("\n--- Test 3: Admin accessing Cardiology document ---")
    result3 = hospital.access_document(doc1_id, "ADM001")
    
    # Test 4: Nurse accessing Emergency document
    print("\n--- Test 4: Emergency Nurse accessing Emergency document ---")
    result4 = hospital.access_document(doc2_id, "NUR001")
    
    # Test 5: Regular doctor trying to access Emergency document
    print("\n--- Test 5: Cardiologist trying to access Emergency document ---")
    result5 = hospital.access_document(doc2_id, "DOC001")
    
    # Test 6: Admin accessing admin-only document
    print("\n--- Test 6: Admin accessing admin-only document ---")
    result6 = hospital.access_document(doc3_id, "ADM001")
    
    # Test 7: Doctor trying to access admin document
    print("\n--- Test 7: Doctor trying to access admin-only document ---")
    result7 = hospital.access_document(doc3_id, "DOC001")
    
    # ========== Summary ==========
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    hospital.print_status()
    
    print("\n✅ Demo completed successfully!")
    print("\nKey Features Demonstrated:")
    print("  - CP-ABE encryption with attribute-based access control")
    print("  - Policy-based document access (e.g., Role AND Department)")
    print("  - Fine-grained access control based on user attributes")
    print("  - Secure document management for healthcare")
    print("\n")


if __name__ == "__main__":
    main()

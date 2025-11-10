"""
Document Parser Demo

Demonstrates automatic vital extraction from medical documents.
"""

from utils.document_parser import get_parser


def main():
    """Demo: Document parsing and vital extraction."""
    print("="*70)
    print("  MEDICAL DOCUMENT PARSER DEMO")
    print("="*70 + "\n")
    
    parser = get_parser()
    
    # Sample documents
    documents = [
        """Patient: John Doe
Age: 45 years
Condition: Acute Myocardial Infarction
Blood Pressure: 145/95 mmHg
Heart Rate: 88 bpm
Temperature: 98.6°F
Oxygen Saturation: 98%
Glucose: 95 mg/dL
Total Cholesterol: 220 mg/dL
HDL Cholesterol: 40 mg/dL
Clinical Notes: Patient presents with chest pain and elevated blood pressure.""",
        
        """Patient: Jane Smith
Age: 38
Diagnosis: Routine Checkup
BP: 118/75
HR: 68 bpm
Weight: 65 kg
Height: 165 cm
Cholesterol: 180 mg/dL
HDL: 55 mg/dL
Status: Healthy""",
        
        """Patient: Bob Johnson
Age: 62
Condition: Arrhythmia
Blood Pressure: 155/98
Heart Rate: 105 bpm
Temperature: 99.2°F
Respiratory Rate: 18
Glucose: 110 mg/dL
Total Cholesterol: 260 mg/dL
HDL: 35 mg/dL
Treatment: Medication required"""
    ]
    
    # Parse each document
    for i, doc in enumerate(documents, 1):
        print(f"\n{'='*70}")
        print(f"Document {i}")
        print("="*70)
        
        # Extract vitals
        vitals = parser.extract_vitals(doc)
        patient_info = parser.extract_patient_info(doc)
        
        print("\n📊 Extracted Vitals:")
        for vital, value in vitals.items():
            print(f"  {vital.replace('_', ' ').title()}: {value}")
        
        print("\n👤 Patient Information:")
        for key, value in patient_info.items():
            print(f"  {key.replace('_', ' ').title()}: {value}")
    
    print("\n" + "="*70)
    print("✓ DOCUMENT PARSER DEMO SUCCESSFUL")
    print("="*70)
    print("\nSupported vitals:")
    print("  • Age, Blood Pressure (Systolic/Diastolic)")
    print("  • Heart Rate, Temperature")
    print("  • Oxygen Saturation, Respiratory Rate")
    print("  • Glucose, Weight, Height")
    print("  • Total Cholesterol, HDL, LDL")
    print("\n")


if __name__ == "__main__":
    main()



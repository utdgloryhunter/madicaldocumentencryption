"""
Document Parser

Extracts structured data (vitals, patient info) from medical documents.
"""

import re
from typing import Dict, Any, Optional


class MedicalDocumentParser:
    """Parse medical documents to extract structured data."""
    
    def __init__(self):
        """Initialize the parser."""
        self.vital_patterns = {
            'age': [
                r'age[:\s]+(\d+)',
                r'aged?[:\s]+(\d+)',
                r'(\d+)\s*years?',
                r'(\d+)\s*yo'
            ],
            'systolic_bp': [
                r'systolic[:\s]+(\d+)',
                r'bp[:\s]+(\d+)/(\d+)',
                r'blood\s*pressure[:\s]+(\d+)/(\d+)'
            ],
            'diastolic_bp': [
                r'diastolic[:\s]+(\d+)',
                r'bp[:\s]+\d+/(\d+)',
                r'blood\s*pressure[:\s]+\d+/(\d+)'
            ],
            'heart_rate': [
                r'heart\s*rate[:\s]+(\d+)',
                r'hr[:\s]+(\d+)',
                r'pulse[:\s]+(\d+)',
                r'(\d+)\s*bpm'
            ],
            'temperature': [
                r'temp(erature)?[:\s]+(\d+\.?\d*)',
                r'fever[:\s]+(\d+\.?\d*)'
            ],
            'weight': [
                r'weight[:\s]+(\d+\.?\d*)',
                r'(\d+\.?\d*)\s*kg',
                r'(\d+\.?\d*)\s*lbs?'
            ],
            'height': [
                r'height[:\s]+(\d+\.?\d*)',
                r'(\d+\.?\d*)\s*cm',
                r'(\d+\.?\d*)\s*inches?'
            ],
            'oxygen_saturation': [
                r'oxygen\s*saturation[:\s]+(\d+\.?\d*)',
                r'oxygen[:\s]+(\d+\.?\d*)%',
                r'spo2[:\s]+(\d+\.?\d*)',
                r'o2\s*sat[:\s]+(\d+\.?\d*)'
            ],
            'respiratory_rate': [
                r'respiratory\s*rate[:\s]+(\d+)',
                r'rr[:\s]+(\d+)',
                r'breaths?[:\s]+(\d+)'
            ],
            'glucose': [
                r'glucose[:\s]+(\d+)',
                r'blood\s*sugar[:\s]+(\d+)',
                r'bs[:\s]+(\d+)'
            ],
            'total_cholesterol': [
                r'total\s*cholesterol[:\s]+(\d+)',
                r'cholesterol[:\s]+(\d+)'
            ],
            'hdl_cholesterol': [
                r'hdl[:\s]+(\d+)',
                r'good\s*cholesterol[:\s]+(\d+)'
            ],
            'ldl_cholesterol': [
                r'ldl[:\s]+(\d+)',
                r'bad\s*cholesterol[:\s]+(\d+)'
            ],
            'med_adherence': [
                r'med(ication)?\s*adherence[:\s]+(\d+\.?\d*)',
                r'adherence[:\s]+(\d+\.?\d*)',
                r'compl(iance|iance)[:\s]+(\d+\.?\d*)'
            ],
            'symptom_severity': [
                r'symptom\s*severity[:\s]+(\d+\.?\d*)',
                r'severity[:\s]+(\d+)',
                r'pain\s*level[:\s]+(\d+)',
                r'discomfort[:\s]+(\d+)'
            ]
        }
    
    def extract_vitals(self, document_content: str) -> Dict[str, float]:
        """
        Extract vital signs from document text.
        
        Args:
            document_content: Raw document text
        
        Returns:
            Dictionary of extracted vitals
        """
        vitals = {}
        doc_lower = document_content.lower()
        
        for vital_name, patterns in self.vital_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, doc_lower, re.IGNORECASE)
                if match:
                    # Handle patterns with multiple groups (e.g., BP: 120/80)
                    groups = match.groups()
                    
                    if vital_name == 'systolic_bp' and len(groups) == 2:
                        vitals['systolic_bp'] = float(groups[0])
                        vitals['diastolic_bp'] = float(groups[1])
                        break
                    elif vital_name == 'diastolic_bp' and len(groups) == 2:
                        # Already extracted by systolic pattern
                        continue
                    elif len(groups) >= 1:
                        try:
                            # Use the last group (usually contains the value)
                            # For patterns like r'temp(erature)?[:\s]+(\d+)', group 1 is optional, group 2 is value
                            value = groups[-1] if groups[-1] else groups[0]
                            vitals[vital_name] = float(value)
                            break
                        except (ValueError, IndexError):
                            continue
        
        return vitals
    
    def extract_patient_info(self, document_content: str) -> Dict[str, Any]:
        """
        Extract patient information from document.
        
        Args:
            document_content: Raw document text
        
        Returns:
            Dictionary of patient information
        """
        patient_info = {}
        
        # Extract patient name
        name_match = re.search(r'patient[:\s]+([A-Za-z\s]+)', document_content, re.IGNORECASE)
        if name_match:
            patient_info['patient_name'] = name_match.group(1).strip()
        
        # Extract condition/diagnosis
        condition_match = re.search(r'(?:condition|diagnosis)[:\s]+([A-Za-z\s]+)', document_content, re.IGNORECASE)
        if condition_match:
            patient_info['diagnosis'] = condition_match.group(1).strip()
        
        # Extract age
        age_match = re.search(r'(?:age|aged)[:\s]+(\d+)', document_content, re.IGNORECASE)
        if age_match:
            patient_info['age'] = int(age_match.group(1))
        
        return patient_info
    
    def parse_document(self, document_content: str) -> Dict[str, Any]:
        """
        Parse a complete document and extract all structured data.
        
        Args:
            document_content: Raw document text
        
        Returns:
            Dictionary with parsed data
        """
        vitals = self.extract_vitals(document_content)
        patient_info = self.extract_patient_info(document_content)
        
        return {
            'patient_info': patient_info,
            'vitals': vitals,
            'document_content': document_content
        }


# Global parser instance
_parser_instance: Optional[MedicalDocumentParser] = None


def get_parser() -> MedicalDocumentParser:
    """Get or create the global parser instance."""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = MedicalDocumentParser()
    return _parser_instance



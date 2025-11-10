"""
Multi-layer encryption combining ABE (access control) and HE (computation).

This module provides:
1. ABE for document access control (policy-based)
2. HE for privacy-preserving computation on encrypted data
3. Combined encryption/decryption for hospital documents
"""

from typing import Dict, List, Any, Optional, Tuple
from .abe_client import ABEClient
from .he_wrapper import HECrypto


class MultiLayerEncryption:
    """
    Multi-layer encryption system combining ABE + HE.
    
    Architecture:
    - ABE layer: Controls WHO can access documents (policy-based)
    - HE layer: Enables computation on encrypted data (add, multiply, sum)
    
    Use case: Hospital can compute statistics on patient data without decrypting
    individual records, while maintaining fine-grained access control.
    """
    
    def __init__(self, abe_base_url: str = "http://localhost:8080"):
        """
        Initialize multi-layer encryption system.
        
        Args:
            abe_base_url: URL of ABE service (default: localhost:8080)
        """
        self.abe_client = ABEClient(abe_base_url)
        self.he = HECrypto()
        print("✓ Multi-layer encryption system initialized")
        print("  - ABE: Attribute-Based Encryption for access control")
        print("  - HE: Homomorphic Encryption for computation")
    
    def encrypt_document(
        self,
        document_content: str,
        policy: str,
        numerical_data: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Encrypt a document with ABE + HE.
        
        Args:
            document_content: Document text/JSON
            policy: ABE access policy
            numerical_data: List of numerical values for HE encryption
        
        Returns:
            Dict with:
            - 'abe_ciphertext': ABE-encrypted content
            - 'he_encrypted_data': List of HE-encrypted values
            - 'policy': Original policy
        """
        # ABE encryption for document content
        abe_ct = self.abe_client.encrypt(document_content, policy)
        
        # HE encryption for numerical data
        he_data = None
        if numerical_data:
            he_data = [self.he.encrypt_float(val) for val in numerical_data]
        
        result = {
            'abe_ciphertext': abe_ct,
            'he_encrypted_data': he_data,
            'policy': policy,
            'has_numerical_data': he_data is not None
        }
        
        print(f"✓ Document encrypted with ABE + {'HE' if he_data else 'ABE only'}")
        return result
    
    def decrypt_document(
        self,
        encrypted_doc: Dict[str, Any],
        user_attributes: List[str]
    ) -> Optional[Tuple[str, List[float]]]:
        """
        Decrypt a multi-layer encrypted document.
        
        Args:
            encrypted_doc: Encrypted document from encrypt_document()
            user_attributes: User's attributes for ABE decryption
        
        Returns:
            Tuple of (decrypted_content, decrypted_numerical_data) or None
        """
        # Generate user key for ABE
        key = self.abe_client.keygen(user_attributes)
        
        # Attempt ABE decryption
        abe_ct = encrypted_doc['abe_ciphertext']
        content = self.abe_client.decrypt(abe_ct, key)
        
        if content is None:
            print("✗ Access denied: Attributes do not satisfy policy")
            return None
        
        # Decrypt HE data if present
        numerical_data = None
        if encrypted_doc.get('has_numerical_data') and encrypted_doc.get('he_encrypted_data'):
            he_values = encrypted_doc['he_encrypted_data']
            numerical_data = [self.he.decrypt(he_val) for he_val in he_values]
        
        print(f"✓ Document decrypted successfully")
        return (content, numerical_data)
    
    def compute_on_encrypted_data(
        self,
        encrypted_values: List[Any],
        operation: str = 'sum'
    ) -> Any:
        """
        Perform computation on HE-encrypted values.
        
        Args:
            encrypted_values: List of HE-encrypted values
            operation: Operation to perform ('sum', 'mean', 'max', 'min')
        
        Returns:
            EncryptedNumber (still encrypted)
        """
        if not encrypted_values:
            return None
        
        if operation == 'sum':
            result = self.he.sum_encrypted_list(encrypted_values)
        elif operation == 'mean':
            total = self.he.sum_encrypted_list(encrypted_values)
            count = len(encrypted_values)
            result = self.he.multiply(total, 1.0 / count)
        else:
            raise ValueError(f"Unsupported operation: {operation}")
        
        print(f"✓ Computed {operation} on encrypted data")
        return result
    
    def compute_statistics(
        self,
        documents: List[Dict[str, Any]],
        operation: str = 'sum'
    ) -> Optional[float]:
        """
        Compute statistics across multiple encrypted documents.
        
        Args:
            documents: List of encrypted documents (from encrypt_document)
            operation: Statistical operation ('sum', 'mean', etc.)
        
        Returns:
            Decrypted statistical result or None
        """
        if not documents:
            return None
        
        # Extract HE data from all documents
        all_he_values = []
        for doc in documents:
            if doc.get('he_encrypted_data'):
                all_he_values.extend(doc['he_encrypted_data'])
        
        if not all_he_values:
            print("✗ No HE data found in documents")
            return None
        
        # Compute on encrypted data
        encrypted_result = self.compute_on_encrypted_data(all_he_values, operation)
        
        # Decrypt final result
        result = self.he.decrypt(encrypted_result)
        print(f"✓ Statistics computed: {operation} = {result}")
        return result



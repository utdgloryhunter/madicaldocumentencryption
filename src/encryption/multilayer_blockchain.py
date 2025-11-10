"""
Multi-layer encryption + Blockchain for complete hospital security.

Combines:
1. ABE (Attribute-Based Encryption) for access control
2. HE (Homomorphic Encryption) for computation
3. Blockchain for immutable audit trail

This provides the complete triple-layer security architecture.
"""

from typing import Dict, List, Any, Optional, Tuple
from .abe_client import ABEClient
from .he_wrapper import HECrypto
from blockchain.simple_blockchain import AuditBlockchain


class SecureHospitalSystem:
    """
    Complete secure hospital system with ABE + HE + Blockchain.
    
    Architecture:
    - ABE: WHO can access documents (policy-based)
    - HE: WHAT can be computed on encrypted data
    - Blockchain: WHEN events happened (immutable audit trail)
    """
    
    def __init__(self, hospital_id: str, abe_base_url: str = "http://localhost:8080"):
        """
        Initialize secure hospital system.
        
        Args:
            hospital_id: Hospital identifier
            abe_base_url: URL of ABE service
        """
        self.hospital_id = hospital_id
        self.abe_client = ABEClient(abe_base_url)
        self.he = HECrypto()
        self.blockchain = AuditBlockchain()
        
        print(f"✓ Secure Hospital System initialized: {hospital_id}")
        print("  - ABE: Access control")
        print("  - HE: Encrypted computation")
        print("  - Blockchain: Audit trail")
    
    def upload_document(
        self,
        document_content: str,
        policy: str,
        uploader_id: str,
        numerical_data: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Upload and encrypt a document with full audit logging.
        
        Args:
            document_content: Document content
            policy: ABE access policy
            uploader_id: User ID of uploader
            numerical_data: Numerical values for HE encryption
        
        Returns:
            Encrypted document metadata
        """
        import uuid
        doc_id = str(uuid.uuid4())[:8]
        
        # Encrypt with ABE + HE
        encrypted = self.abe_client.encrypt(document_content, policy)
        he_data = None
        if numerical_data:
            he_data = [self.he.encrypt_float(val) for val in numerical_data]
        
        # Log to blockchain
        self.blockchain.log_access_event(
            event_type='upload',
            user_id=uploader_id,
            document_id=doc_id,
            hospital_id=self.hospital_id,
            authorized=True,
            policy=policy
        )
        
        result = {
            'document_id': doc_id,
            'abe_ciphertext': encrypted,
            'he_encrypted_data': he_data,
            'policy': policy,
            'hospital_id': self.hospital_id
        }
        
        print(f"✓ Document {doc_id} uploaded and encrypted")
        return result
    
    def access_document(
        self,
        encrypted_doc: Dict[str, Any],
        user_id: str,
        user_attributes: List[str]
    ) -> Optional[Tuple[str, List[float]]]:
        """
        Access (decrypt) a document with full audit logging.
        
        Args:
            encrypted_doc: Encrypted document metadata
            user_id: User identifier
            user_attributes: User's attributes
        
        Returns:
            Tuple of (content, numerical_data) or None if denied
        """
        doc_id = encrypted_doc.get('document_id', 'unknown')
        policy = encrypted_doc.get('policy', '')
        
        # Generate user key for ABE
        key = self.abe_client.keygen(user_attributes)
        
        # Attempt decryption
        abe_ct = encrypted_doc['abe_ciphertext']
        content = self.abe_client.decrypt(abe_ct, key)
        
        # Log to blockchain (granted or denied)
        self.blockchain.log_access_event(
            event_type='decrypt',
            user_id=user_id,
            document_id=doc_id,
            hospital_id=self.hospital_id,
            authorized=(content is not None),
            policy=policy
        )
        
        if content is None:
            print(f"✗ Access denied: User {user_id} cannot decrypt document {doc_id}")
            return None
        
        # Decrypt HE data if present
        numerical_data = None
        if encrypted_doc.get('he_encrypted_data'):
            he_values = encrypted_doc['he_encrypted_data']
            numerical_data = [self.he.decrypt(he_val) for he_val in he_values]
        
        print(f"✓ Access granted: User {user_id} decrypted document {doc_id}")
        return (content, numerical_data)
    
    def compute_statistics(
        self,
        documents: List[Dict[str, Any]],
        operation: str = 'mean'
    ) -> Optional[float]:
        """
        Compute statistics across encrypted documents.
        
        Args:
            documents: List of encrypted documents
            operation: Statistical operation ('sum', 'mean', etc.)
        
        Returns:
            Statistical result or None
        """
        if not documents:
            return None
        
        # Log computation event
        self.blockchain.log_access_event(
            event_type='compute',
            user_id='system',
            document_id=f"stats_{operation}",
            hospital_id=self.hospital_id,
            authorized=True,
            policy='system_operation'
        )
        
        # Extract and aggregate HE data
        all_he_values = []
        for doc in documents:
            if doc.get('he_encrypted_data'):
                all_he_values.extend(doc['he_encrypted_data'])
        
        if not all_he_values:
            return None
        
        # Compute on encrypted data
        encrypted_result = self.he.multiply(
            self.he.sum_encrypted_list(all_he_values),
            1.0 / len(all_he_values) if operation == 'mean' else 1.0
        )
        
        result = self.he.decrypt(encrypted_result)
        print(f"✓ Statistics computed: {operation} = {result}")
        return result
    
    def get_audit_trail(self) -> List[Dict[str, Any]]:
        """Get complete audit trail from blockchain."""
        return self.blockchain.get_audit_trail()
    
    def print_audit_report(self) -> None:
        """Print a formatted audit report."""
        events = self.get_audit_trail()
        
        print("\n" + "="*60)
        print(f"AUDIT REPORT - {self.hospital_id}")
        print("="*60)
        print(f"Total events: {len(events)}")
        
        granted = [e for e in events if e['authorized']]
        denied = [e for e in events if not e['authorized']]
        
        print(f"Granted: {len(granted)}")
        print(f"Denied: {len(denied)}")
        
        print("\nEvent details:")
        for i, event in enumerate(events[-10:], 1):  # Last 10 events
            status = "✓" if event['authorized'] else "✗"
            print(f"{i}. {status} [{event['timestamp']}] {event['user_id']} -> {event['document_id']}")
        
        print("="*60 + "\n")
    
    def validate_blockchain(self) -> bool:
        """Validate blockchain integrity."""
        return self.blockchain.is_valid()


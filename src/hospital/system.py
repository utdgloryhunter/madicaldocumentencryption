"""
Hospital System for managing medical documents with ABE encryption.
"""

import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

# Use original ABE wrapper for Charm/Docker
from encryption.abe_wrapper import ABEEncryption
print("✓ Using Charm ABE library")


@dataclass
class User:
    """Represents a hospital user with attributes."""
    user_id: str
    name: str
    attributes: List[str]
    private_key: Dict  # ABE private key
    

@dataclass
class Document:
    """Represents a medical document."""
    document_id: str
    patient_id: str
    document_type: str
    access_policy: str
    encrypted_content: Dict  # ABE ciphertext
    uploaded_by: str
    upload_date: str
    metadata: Dict


class HospitalSystem:
    """
    Hospital system for managing medical documents with ABE encryption.
    
    Features:
    - User management with attributes
    - Document upload and encryption
    - Secure document access based on ABE policies
    - Multi-document support
    """
    
    def __init__(self, hospital_id: str, hospital_name: str, data_dir: str = "data"):
        """
        Initialize the hospital system.
        
        Args:
            hospital_id: Unique identifier for the hospital
            hospital_name: Name of the hospital
            data_dir: Directory to store documents and data
        """
        self.hospital_id = hospital_id
        self.hospital_name = hospital_name
        self.data_dir = Path(data_dir) / hospital_id
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize ABE encryption
        self.abe = ABEEncryption()
        self.abe.setup()
        
        # Storage
        self.users: Dict[str, User] = {}
        self.documents: Dict[str, Document] = {}
        
        print(f"Hospital System Initialized: {hospital_name} ({hospital_id})")
        print(f"ABE System Setup Complete")
    
    def register_user(self, user_id: str, name: str, attributes: List[str]) -> User:
        """
        Register a new user in the system.
        
        Args:
            user_id: Unique identifier for the user
            name: Full name of the user
            attributes: List of attributes (e.g., ["Role:Doctor", "Department:Cardiology"])
        
        Returns:
            User object
        """
        # Generate ABE private key for the user
        private_key = self.abe.generate_user_key(attributes)
        
        # Create user object
        user = User(
            user_id=user_id,
            name=name,
            attributes=attributes,
            private_key=private_key
        )
        
        # Store user
        self.users[user_id] = user
        
        print(f"User registered: {name} ({user_id})")
        print(f"Attributes: {', '.join(attributes)}")
        
        return user
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Retrieve a user by ID."""
        return self.users.get(user_id)
    
    def upload_document(
        self,
        content: str,
        patient_id: str,
        document_type: str,
        access_policy: str,
        uploaded_by: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Upload and encrypt a document.
        
        Args:
            content: Document content (will be encrypted)
            patient_id: Patient identifier
            document_type: Type of document (e.g., "diagnosis", "prescription")
            access_policy: ABE policy (e.g., "(Role:Doctor AND Department:Cardiology)")
            uploaded_by: User ID of the uploader
            metadata: Additional metadata
        
        Returns:
            Document ID
        """
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Encrypt the document content
        encrypted_content = self.abe.encrypt(content, access_policy)
        
        # Create document object
        document = Document(
            document_id=document_id,
            patient_id=patient_id,
            document_type=document_type,
            access_policy=access_policy,
            encrypted_content=encrypted_content,
            uploaded_by=uploaded_by,
            upload_date=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        # Store document
        self.documents[document_id] = document
        
        # Save to disk
        self._save_document(document)
        
        print(f"\nDocument uploaded: {document_id}")
        print(f"Type: {document_type}")
        print(f"Patient: {patient_id}")
        print(f"Policy: {access_policy}")
        
        return document_id
    
    def access_document(self, document_id: str, user_id: str) -> Optional[str]:
        """
        Access (decrypt) a document.
        
        Args:
            document_id: Document identifier
            user_id: User attempting to access
        
        Returns:
            Decrypted content or None if access denied
        """
        # Get user and document
        user = self.users.get(user_id)
        document = self.documents.get(document_id)
        
        if not user:
            print(f"User not found: {user_id}")
            return None
        
        if not document:
            print(f"Document not found: {document_id}")
            return None
        
        # Attempt decryption
        print(f"\nAttempting to decrypt document {document_id}")
        print(f"User: {user.name} ({user_id})")
        print(f"User attributes: {', '.join(user.attributes)}")
        print(f"Document policy: {document.access_policy}")
        
        decrypted = self.abe.decrypt(document.encrypted_content, user.private_key)
        
        if decrypted is None:
            print("❌ Access denied: Policy not satisfied")
            return None
        else:
            print("✅ Access granted: Document decrypted successfully")
            if isinstance(decrypted, bytes):
                return decrypted.decode()
            return decrypted
    
    def list_documents(self) -> List[Dict]:
        """List all documents in the system."""
        return [
            {
                'document_id': doc.document_id,
                'patient_id': doc.patient_id,
                'type': doc.document_type,
                'uploaded_by': doc.uploaded_by,
                'upload_date': doc.upload_date,
                'access_policy': doc.access_policy
            }
            for doc in self.documents.values()
        ]
    
    def list_users(self) -> List[Dict]:
        """List all users in the system."""
        return [
            {
                'user_id': user.user_id,
                'name': user.name,
                'attributes': user.attributes
            }
            for user in self.users.values()
        ]
    
    def _save_document(self, document: Document):
        """Save document to disk."""
        doc_file = self.data_dir / f"{document.document_id}.json"
        
        # Convert to serializable format
        doc_dict = {
            'document_id': document.document_id,
            'patient_id': document.patient_id,
            'document_type': document.document_type,
            'access_policy': document.access_policy,
            'uploaded_by': document.uploaded_by,
            'upload_date': document.upload_date,
            'metadata': document.metadata,
            # Note: encrypted_content contains group elements that can't be easily serialized
            # In production, you'd need to serialize these properly
            'encrypted_content_serialized': str(document.encrypted_content)
        }
        
        with open(doc_file, 'w') as f:
            json.dump(doc_dict, f, indent=2)
    
    def print_status(self):
        """Print system status."""
        print("\n" + "="*50)
        print(f"Hospital: {self.hospital_name} ({self.hospital_id})")
        print("="*50)
        print(f"Users: {len(self.users)}")
        print(f"Documents: {len(self.documents)}")
        print("="*50 + "\n")

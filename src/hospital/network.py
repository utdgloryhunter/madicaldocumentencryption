"""
Multi-Hospital Network

Manages multiple hospitals with different staff roles and secure document sharing.
"""

from typing import Dict, List, Any, Optional, Set
from encryption.complete_secure_system import CompleteSecureSystem
import uuid
import json
import pickle
from pathlib import Path


STANDARD_DEPARTMENTS: List[str] = [
    "Cardiology",
    "Neurology",
    "Surgery",
    "Oncology"
]


class HospitalUser:
    """Represents a user in the hospital network."""
    
    def __init__(
        self,
        user_id: str,
        name: str,
        role: str,
        department: str,
        clearance_level: int = 3,
        hospital_id: str = ""
    ):
        """Initialize a hospital user."""
        self.user_id = user_id
        self.name = name
        self.role = role  # Doctor, Nurse, Admin, IT, etc.
        self.department = department  # Cardiology, Emergency, IT, etc.
        self.clearance_level = clearance_level
        self.hospital_id = hospital_id
        self.attributes = self._generate_attributes()
    
    def _generate_attributes(self) -> List[str]:
        """Generate ABE attributes from user profile."""
        attrs = [
            f"Role:{self.role}",
            f"Department:{self.department}",
            f"Clearance:{self.clearance_level}",
            f"Hospital:{self.hospital_id}"
        ]
        return attrs
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'user_id': self.user_id,
            'name': self.name,
            'role': self.role,
            'department': self.department,
            'clearance_level': self.clearance_level,
            'hospital_id': self.hospital_id,
            'attributes': self.attributes
        }


class Hospital:
    """Represents a hospital in the network."""
    
    def __init__(
        self,
        hospital_id: str,
        hospital_name: str,
        location: str,
        departments: List[str]
    ):
        """Initialize a hospital."""
        self.hospital_id = hospital_id
        self.hospital_name = hospital_name
        self.location = location
        self.departments = list(STANDARD_DEPARTMENTS)
        
        # Secure system for this hospital
        self.secure_system = CompleteSecureSystem(hospital_id)
        
        # Users
        self.users: Dict[str, HospitalUser] = {}
        
        # Documents stored at this hospital
        self.documents: Dict[str, Dict[str, Any]] = {
            record['document_id']: record
            for record in self.secure_system.list_patient_records()
        }
        
        print(f"✓ Hospital initialized: {hospital_name} ({hospital_id})")
    
    def add_user(self, user: HospitalUser) -> None:
        """Add a user to this hospital."""
        user.hospital_id = self.hospital_id
        user.attributes = user._generate_attributes()
        self.users[user.user_id] = user
        print(f"  ✓ User added: {user.name} ({user.role})")
    
    def upload_document(
        self,
        document_content: str,
        policy: str,
        uploader_id: str,
        vitals: Optional[Dict[str, float]] = None,
        document_type: str = "medical_record"
    ) -> str:
        """Upload a document to this hospital."""
        record = self.secure_system.upload_patient_record(
            document_content=document_content,
            policy=policy,
            uploader_id=uploader_id,
            vitals=vitals
        )
        
        doc_id = record.get('document_id', str(uuid.uuid4())[:8])
        self.documents[doc_id] = record
        return doc_id
    
    def access_document(
        self,
        doc_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Attempt to access a document."""
        if doc_id not in self.documents:
            return None
        
        document = self.documents[doc_id]
        user = self.users.get(user_id)
        
        if not user:
            return {'error': 'User not found'}
        
        result = self.secure_system.access_document(
            document,
            user_id,
            user.attributes
        )
        
        return result
    
    def get_users(self) -> List[HospitalUser]:
        """Get all users in this hospital."""
        return list(self.users.values())
    
    def get_documents(self) -> List[Dict[str, Any]]:
        """Get all documents in this hospital."""
        return list(self.documents.values())
    
    def get_audit_trail(self) -> List[Dict[str, Any]]:
        """Get audit trail for this hospital."""
        return self.secure_system.get_audit_trail()


class MultiHospitalNetwork:
    """
    Multi-hospital network for secure document sharing.
    
    Manages multiple hospitals with different staff roles and secure
    document sharing based on ABE policies.
    
    Supports persistent storage to preserve state across restarts.
    """
    
    def __init__(self, storage_path: str = "data/network"):
        """Initialize the multi-hospital network."""
        self.hospitals: Dict[str, Hospital] = {}
        self.global_documents: Dict[str, Dict[str, Any]] = {}
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        print("✓ Multi-Hospital Network initialized")
        
        # Try to load existing data
        self._load_from_storage()
    
    def register_hospital(
        self,
        hospital_id: str,
        hospital_name: str,
        location: str,
        departments: Optional[List[str]] = None
    ) -> Hospital:
        """Register a new hospital in the network."""
        department_list = departments or STANDARD_DEPARTMENTS
        hospital = Hospital(hospital_id, hospital_name, location, department_list)
        self.hospitals[hospital_id] = hospital
        print(f"✓ Hospital registered: {hospital_name}")
        return hospital
    
    def add_user_to_hospital(
        self,
        hospital_id: str,
        user_id: str,
        name: str,
        role: str,
        department: str,
        clearance_level: int = 3
    ) -> None:
        """Add a user to a specific hospital."""
        if hospital_id not in self.hospitals:
            raise ValueError(f"Hospital {hospital_id} not found")
        
        user = HospitalUser(user_id, name, role, department, clearance_level, hospital_id)
        self.hospitals[hospital_id].add_user(user)
    
    def share_document(
        self,
        source_hospital_id: str,
        doc_id: str,
        target_hospital_id: str,
        sharing_policy: str
    ) -> bool:
        """
        Share a document between hospitals.
        
        The document is shared using ABE policies that control access
        based on attributes (role, department, clearance, etc.).
        """
        if source_hospital_id not in self.hospitals:
            return False
        
        hospital = self.hospitals[source_hospital_id]
        
        if doc_id not in hospital.documents:
            return False
        
        document = hospital.documents[doc_id].copy()
        source_record_full = hospital.secure_system.records.get(doc_id)
        if not source_record_full:
            return False
        plaintext = source_record_full.get('document_plaintext')
        vitals = source_record_full.get('vitals_raw')
        if not plaintext:
            print(f"⚠ Cannot share document {doc_id}: plaintext unavailable")
            return False
        
        # Ensure sharing policy includes target hospital attribute
        target_clause = f"Hospital:{target_hospital_id}"
        if target_clause not in sharing_policy:
            if sharing_policy.strip().startswith('(') and sharing_policy.strip().endswith(')'):
                sharing_policy = f"({sharing_policy} AND {target_clause})"
            else:
                sharing_policy = f"({sharing_policy} AND {target_clause})"
        
        # Add sharing metadata
        document['shared_from'] = source_hospital_id
        document['shared_to'] = target_hospital_id
        document['sharing_policy'] = sharing_policy
        
        if target_hospital_id in self.hospitals:
            target_hospital = self.hospitals[target_hospital_id]
            shared_record = target_hospital.secure_system.upload_patient_record(
                document_content=plaintext,
                policy=sharing_policy,
                uploader_id=f"SHARED_{source_hospital_id}",
                vitals=vitals
            )
            target_doc_id = shared_record.get('document_id')
            shared_record['shared_from'] = source_hospital_id
            shared_record['shared_original_id'] = doc_id
            shared_record['shared_policy'] = sharing_policy
            target_hospital.documents[target_doc_id] = shared_record
            document['shared_copy_id'] = target_doc_id
        
        # Also store in global documents
        self.global_documents[doc_id] = document
        
        print(f"✓ Document shared: {source_hospital_id} → {target_hospital_id}")
        return True
    
    def cross_hospital_access(
        self,
        hospital_id: str,
        doc_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Attempt to access a shared document from another hospital."""
        if hospital_id not in self.hospitals:
            return None
        
        return self.hospitals[hospital_id].access_document(doc_id, user_id)
    
    def get_network_status(self) -> Dict[str, Any]:
        """Get status of the entire network."""
        status = {
            'num_hospitals': len(self.hospitals),
            'total_users': 0,
            'total_documents': 0,
            'hospitals': {}
        }
        
        for hospital_id, hospital in self.hospitals.items():
            users = hospital.get_users()
            documents = hospital.get_documents()
            
            status['total_users'] += len(users)
            status['total_documents'] += len(documents)
            
            status['hospitals'][hospital_id] = {
                'name': hospital.hospital_name,
                'location': hospital.location,
                'num_users': len(users),
                'num_documents': len(documents),
                'departments': hospital.departments
            }
        
        return status
    
    def get_all_shared_documents(self) -> List[Dict[str, Any]]:
        """Get all shared documents in the network."""
        return list(self.global_documents.values())
    
    def get_all_audit_trails(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get audit trails from all hospitals."""
        trails = {}
        for hospital_id, hospital in self.hospitals.items():
            trails[hospital_id] = hospital.get_audit_trail()
        return trails
    
    def _save_to_storage(self):
        """Save network state to persistent storage."""
        try:
            # Note: This is a simplified save - in production would need proper serialization
            # of the CompleteSecureSystem objects which contain blockchain state
            data = {
                'hospitals': {hid: {
                    'hospital_id': hid,
                    'hospital_name': hosp.hospital_name,
                    'location': hosp.location,
                    'departments': hosp.departments
                } for hid, hosp in self.hospitals.items()},
                'global_documents': self.global_documents
            }
            
            with open(self.storage_path / 'network.json', 'w') as f:
                json.dump(data, f, indent=2)
            
            print("✓ Network state saved")
        except Exception as e:
            print(f"⚠ Could not save network state: {e}")
    
    def _load_from_storage(self):
        """Load network state from persistent storage."""
        try:
            storage_file = self.storage_path / 'network.json'
            if storage_file.exists():
                with open(storage_file, 'r') as f:
                    data = json.load(f)
                
                # Restore hospitals structure
                for hid, hosp_data in data.get('hospitals', {}).items():
                    hosp = self.register_hospital(
                        hid,
                        hosp_data['hospital_name'],
                        hosp_data['location'],
                        hosp_data['departments']
                    )
                
                self.global_documents = data.get('global_documents', {})
                print("✓ Loaded network state from storage")
            else:
                print("ℹ No existing network state found")
        except Exception as e:
            print(f"⚠ Could not load network state: {e}")


def create_demo_network() -> MultiHospitalNetwork:
    """Create a demo multi-hospital network with sample data."""
    network = MultiHospitalNetwork()
    
    # Hospital 1: City General Hospital
    hosp1 = network.register_hospital(
        "HOSP001",
        "City General Hospital",
        "New York, NY",
        STANDARD_DEPARTMENTS
    )
    
    # Hospital 2: Metropolitan Medical Center
    hosp2 = network.register_hospital(
        "HOSP002",
        "Metropolitan Medical Center",
        "Boston, MA",
        STANDARD_DEPARTMENTS
    )
    
    # Hospital 3: Regional Health Network
    hosp3 = network.register_hospital(
        "HOSP003",
        "Regional Health Network",
        "Chicago, IL",
        STANDARD_DEPARTMENTS
    )
    
    # Add staff to Hospital 1
    network.add_user_to_hospital("HOSP001", "DOC001", "Dr. Sarah Chen", "Doctor", "Cardiology", 4)
    network.add_user_to_hospital("HOSP001", "DOC002", "Dr. Michael Roberts", "Doctor", "Emergency", 5)
    network.add_user_to_hospital("HOSP001", "NUR001", "Nurse Emma Johnson", "Nurse", "Cardiology", 3)
    network.add_user_to_hospital("HOSP001", "ADM001", "Admin Mark Davis", "Admin", "IT", 4)
    
    # Add staff to Hospital 2
    network.add_user_to_hospital("HOSP002", "DOC003", "Dr. Jennifer Lee", "Doctor", "Cardiology", 4)
    network.add_user_to_hospital("HOSP002", "DOC004", "Dr. James Wilson", "Doctor", "Neurology", 5)
    network.add_user_to_hospital("HOSP002", "NUR002", "Nurse David Brown", "Nurse", "Emergency", 3)
    
    # Add staff to Hospital 3
    network.add_user_to_hospital("HOSP003", "DOC005", "Dr. Lisa Anderson", "Doctor", "Emergency", 4)
    network.add_user_to_hospital("HOSP003", "DOC006", "Dr. Robert Taylor", "Doctor", "Surgery", 5)
    network.add_user_to_hospital("HOSP003", "NUR003", "Nurse Patricia White", "Nurse", "Pediatrics", 3)
    
    print(f"\n✓ Demo network created with {len(network.hospitals)} hospitals")
    return network


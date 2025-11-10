"""
Authentication and User Management

Handles user login, session management, and persistent storage.
"""

import hashlib
import json
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime
import secrets


class UserAuth:
    """
    User authentication system with persistent storage.
    
    Supports password hashing, session management, and user roles.
    """
    
    def __init__(self, storage_path: str = "data/auth"):
        """Initialize authentication system."""
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.users_file = self.storage_path / "users.json"
        self.sessions_file = self.storage_path / "sessions.json"
        
        # Load existing users
        self.users = self._load_users()
        
        # Active sessions (user_id -> session_token)
        self.active_sessions: Dict[str, str] = {}
        
        print(f"✓ Authentication system initialized")
    
    def _load_users(self) -> Dict[str, Dict]:
        """Load users from persistent storage."""
        if self.users_file.exists():
            try:
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                    print(f"✓ Loaded {len(data)} users from storage")
                    return data
            except Exception as e:
                print(f"⚠ Could not load users: {e}")
                return self._create_default_users()
        else:
            return self._create_default_users()
    
    def _create_default_users(self) -> Dict[str, Dict]:
        """Create default users for the demo."""
        default_users = {
            "DOC001": {
                "password_hash": self._hash_password("doctor123"),
                "name": "Dr. Sarah Chen",
                "role": "Doctor",
                "department": "Cardiology",
                "clearance": 4,
                "hospital_id": "HOSP001"
            },
            "DOC002": {
                "password_hash": self._hash_password("doctor456"),
                "name": "Dr. Michael Roberts",
                "role": "Doctor",
                "department": "Surgery",
                "clearance": 5,
                "hospital_id": "HOSP001"
            },
            "NUR001": {
                "password_hash": self._hash_password("nurse123"),
                "name": "Nurse Emma Johnson",
                "role": "Nurse",
                "department": "Cardiology",
                "clearance": 3,
                "hospital_id": "HOSP001"
            },
            "DOC003": {
                "password_hash": self._hash_password("doctor789"),
                "name": "Dr. Jennifer Lee",
                "role": "Doctor",
                "department": "Cardiology",
                "clearance": 4,
                "hospital_id": "HOSP002"
            },
            "DOC004": {
                "password_hash": self._hash_password("doctor000"),
                "name": "Dr. James Wilson",
                "role": "Doctor",
                "department": "Neurology",
                "clearance": 5,
                "hospital_id": "HOSP002"
            },
            "DOC005": {
                "password_hash": self._hash_password("doctor111"),
                "name": "Dr. Lisa Anderson",
                "role": "Doctor",
                "department": "Oncology",
                "clearance": 4,
                "hospital_id": "HOSP003"
            },
            "ADM001": {
                "password_hash": self._hash_password("admin123"),
                "name": "Admin Mark Davis",
                "role": "Administrator",
                "department": None,
                "clearance": 4,
                "hospital_id": "HOSP001"
            }
        }
        
        # Save default users
        self._save_users(default_users)
        print("✓ Created default users")
        return default_users
    
    def _hash_password(self, password: str) -> str:
        """Hash a password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _save_users(self, users: Optional[Dict] = None):
        """Save users to persistent storage."""
        users_to_save = users or self.users
        
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users_to_save, f, indent=2)
        except Exception as e:
            print(f"⚠ Could not save users: {e}")
    
    def register_user(
        self,
        user_id: str,
        password: str,
        name: str,
        role: str,
        department: str,
        clearance: int,
        hospital_id: str
    ) -> bool:
        """
        Register a new user.
        
        Returns:
            True if registration successful
        """
        if user_id in self.users:
            return False
        
        self.users[user_id] = {
            "password_hash": self._hash_password(password),
            "name": name,
            "role": role,
            "department": department,
            "clearance": clearance,
            "hospital_id": hospital_id
        }
        
        self._save_users()
        print(f"✓ Registered user: {name}")
        return True
    
    def login(self, user_id: str, password: str) -> Tuple[bool, Optional[str]]:
        """
        Authenticate a user and create a session.
        
        Returns:
            (success, session_token)
        """
        if user_id not in self.users:
            return False, None
        
        user = self.users[user_id]
        password_hash = self._hash_password(password)
        
        if password_hash != user["password_hash"]:
            return False, None
        
        # Create session
        session_token = secrets.token_urlsafe(32)
        self.active_sessions[user_id] = session_token
        
        print(f"✓ Login successful: {user['name']}")
        return True, session_token
    
    def logout(self, user_id: str) -> None:
        """Log out a user."""
        if user_id in self.active_sessions:
            del self.active_sessions[user_id]
            print(f"✓ Logged out: {user_id}")
    
    def validate_session(self, user_id: str, session_token: str) -> bool:
        """Validate a session token."""
        return self.active_sessions.get(user_id) == session_token
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user information."""
        return self.users.get(user_id)
    
    def get_user_attributes(self, user_id: str) -> list:
        """Get user ABE attributes."""
        user = self.get_user(user_id)
        if not user:
            return []
        
        attrs = [
            f"Role:{user['role']}",
            f"Department:{user['department']}" if user.get('department') else None,
            f"Clearance:{user['clearance']}",
            f"Hospital:{user['hospital_id']}"
        ]
        return [a for a in attrs if a]
    
    def get_all_users(self) -> Dict[str, Dict]:
        """Get all registered users."""
        return self.users.copy()


# Global auth instance
_auth_instance: Optional[UserAuth] = None


def get_auth() -> UserAuth:
    """Get or create the global auth instance."""
    global _auth_instance
    if _auth_instance is None:
        _auth_instance = UserAuth()
    return _auth_instance


def reset_auth():
    """Reset the auth instance (for testing)."""
    global _auth_instance
    _auth_instance = None



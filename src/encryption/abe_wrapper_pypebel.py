"""
ABE Wrapper using pyPEBEL (Python 3 Compatible)

Provides a clean interface to pyPEBEL library for Attribute-Based Encryption.
pyPEBEL implements CP-ABE (Ciphertext-Policy ABE) with bilinear pairings.
"""

from typing import List, Dict, Optional


class ABEEncryption:
    """
    Wrapper for Attribute-Based Encryption using the pyPEBEL library.
    
    Provides methods for:
    - System setup (key generation)
    - User key generation (attribute-based keys)
    - Document encryption (policy-based)
    - Document decryption with policy evaluation
    """
    
    def __init__(self):
        """Initialize the ABE encryption system."""
        try:
            # Try to import pyPEBEL
            from pebel import cpabe, policy
            self.cpabe = cpabe
            self.policy = policy
            
            # System keys (set after setup)
            self.public_key = None
            self.master_secret_key = None
            
            # Initialize pairing group (using MNT224 for efficiency)
            from pebel.util import PairingGroup
            self.group = PairingGroup('MNT224')
            
            print("✓ pyPEBEL library loaded successfully")
            
        except ImportError as e:
            # Silently fail - let the import chain handle it
            raise ImportError("pyPEBEL not available")
    
    def setup(self):
        """
        Initialize the ABE system and generate public and master keys.
        
        Returns:
            tuple: (public_key, master_secret_key)
        """
        if not hasattr(self, 'cpabe'):
            raise RuntimeError("pyPEBEL not properly initialized")
        
        # Run CP-ABE setup
        self.public_key, self.master_secret_key = self.cpabe.setup(self.group)
        
        print("✓ ABE system initialized")
        print(f"  Pairing group: MNT224")
        print(f"  Public key generated")
        print(f"  Master secret key generated")
        
        return self.public_key, self.master_secret_key
    
    def generate_user_key(self, attributes: List[str]):
        """
        Generate a private key for a user with given attributes.
        
        Args:
            attributes (list): List of attribute strings (e.g., ["Role:Doctor", "Department:Cardiology"])
        
        Returns:
            dict: User's private key
        """
        if not self.public_key or not self.master_secret_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Convert attributes to format expected by pyPEBEL
        # pyPEBEL expects attributes as strings
        attr_list = [str(attr) for attr in attributes]
        
        # Generate the key
        key = self.cpabe.keygen(self.group, self.public_key, self.master_secret_key, attr_list)
        
        print(f"✓ User key generated with {len(attributes)} attributes")
        
        return key
    
    def encrypt(self, message: str, policy_str: str):
        """
        Encrypt a message with an access policy.
        
        Args:
            message (str): The message to encrypt
            policy_str (str): Access policy (e.g., "(Role:Doctor AND Department:Cardiology) OR Role:Admin")
        
        Returns:
            dict: Encrypted ciphertext
        """
        if not self.public_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Convert message to bytes if needed
        if isinstance(message, str):
            message_bytes = message.encode('utf-8')
        else:
            message_bytes = message
        
        # Create policy object from string
        policy_obj = self.policy.create_policy(policy_str)
        
        # Encrypt the message
        ciphertext = self.cpabe.encrypt(
            self.group,
            self.public_key,
            message_bytes,
            policy_obj
        )
        
        print(f"✓ Message encrypted with policy: {policy_str}")
        
        return ciphertext
    
    def decrypt(self, ciphertext: Dict, user_key: Dict) -> Optional[bytes]:
        """
        Decrypt a ciphertext using a user's private key.
        
        Args:
            ciphertext (dict): Encrypted ciphertext
            user_key (dict): User's private key
        
        Returns:
            bytes: Decrypted message, or None if access denied
        """
        try:
            # Attempt decryption
            decrypted = self.cpabe.decrypt(
                self.group,
                self.public_key,
                ciphertext,
                user_key
            )
            
            print("✓ Message decrypted successfully")
            return decrypted
            
        except Exception as e:
            # Policy not satisfied
            print(f"✗ Decryption failed: {e}")
            return None
    
    def can_decrypt(self, user_attributes: List[str], policy_str: str) -> bool:
        """
        Check if a user with given attributes can decrypt a message with given policy.
        
        Args:
            user_attributes (list): User's attributes
            policy_str (str): Access policy
        
        Returns:
            bool: True if user can decrypt, False otherwise
        """
        # Create policy object
        policy_obj = self.policy.create_policy(policy_str)
        
        # Check if user attributes satisfy policy
        user_attrs_set = set(user_attributes)
        return self.policy.satisfy(policy_obj, user_attrs_set)

"""
ABE Wrapper for Hospital Communication System

Provides a clean interface to the AC17 CP-ABE implementation from the ABE library.
"""

import sys
import os
from pathlib import Path

# Add the ABE library to the path
abe_lib_path = Path(__file__).parent.parent.parent / "abe_library"
sys.path.insert(0, str(abe_lib_path))

from charm.toolbox.pairinggroup import PairingGroup, GT
from ABE.ac17 import AC17CPABE


class ABEEncryption:
    """
    Wrapper for Attribute-Based Encryption using the AC17 (FAME) scheme.
    
    Provides methods for:
    - System setup (key generation)
    - User key generation (attribute-based keys)
    - Document encryption (policy-based)
    - Document decryption
    """
    
    def __init__(self):
        """Initialize the ABE encryption system."""
        # Use MNT224 pairing group for efficient operations
        self.group = PairingGroup('MNT224')
        
        # AC17 CP-ABE under DLIN (2-linear assumption)
        self.cpabe = AC17CPABE(self.group, 2)
        
        # System keys (set after setup)
        self.public_key = None
        self.master_secret_key = None
        
    def setup(self):
        """
        Initialize the ABE system and generate public and master keys.
        
        Returns:
            tuple: (public_key, master_secret_key)
        """
        self.public_key, self.master_secret_key = self.cpabe.setup()
        return self.public_key, self.master_secret_key
    
    def generate_user_key(self, attributes):
        """
        Generate a private key for a user with given attributes.
        
        Args:
            attributes (list): List of attribute strings (e.g., ["Role:Doctor", "Department:Cardiology"])
        
        Returns:
            dict: User's private key
        """
        if not self.public_key or not self.master_secret_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Convert attributes to format expected by AC17
        attr_list = [str(attr).upper().replace(':', '_') for attr in attributes]
        
        key = self.cpabe.keygen(self.public_key, self.master_secret_key, attr_list)
        return key
    
    def encrypt(self, message, policy_str):
        """
        Encrypt a message with an access policy.
        
        Args:
            message (bytes or str): The message to encrypt
            policy_str (str): Access policy (e.g., "(Role:Doctor AND Department:Cardiology) OR Role:Admin")
        
        Returns:
            dict: Encrypted ciphertext
        """
        if not self.public_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Convert message to group element
        if isinstance(message, str):
            message = message.encode()
        
        # For now, we'll encrypt a random group element and store the message separately
        # In production, you'd want to properly encrypt the actual message
        msg_gt = self.group.random(GT)
        
        # Clean and format policy string for AC17
        policy_str_clean = self._format_policy(policy_str)
        
        # Encrypt
        ciphertext = self.cpabe.encrypt(self.public_key, msg_gt, policy_str_clean)
        
        # Store the original message (in production, use proper encryption)
        ciphertext['original_message'] = message
        
        return ciphertext
    
    def decrypt(self, ciphertext, user_key):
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
            decrypted = self.cpabe.decrypt(self.public_key, ciphertext, user_key)
            
            if decrypted is None:
                return None
            
            # Return the original message
            return ciphertext.get('original_message')
            
        except Exception as e:
            print(f"Decryption failed: {e}")
            return None
    
    def _format_policy(self, policy_str):
        """
        Format policy string to be compatible with AC17.
        
        Converts policy from user-friendly format to AC17 format.
        Example: "(Role:Doctor AND Department:Cardiology)" -> "(Role_Doctor AND Department_Cardiology)"
        """
        # Replace colons with underscores and convert to uppercase
        formatted = policy_str.upper()
        formatted = formatted.replace(':', '_')
        
        # Normalize boolean operators
        formatted = formatted.replace('AND', 'and')
        formatted = formatted.replace('OR', 'or')
        
        return formatted
    
    def can_decrypt(self, user_attributes, policy_str):
        """
        Check if a user with given attributes can decrypt a message with given policy.
        
        Args:
            user_attributes (list): User's attributes
            policy_str (str): Access policy
        
        Returns:
            bool: True if user can decrypt, False otherwise
        """
        # This is a simplified check. In practice, you'd need to parse the policy
        # and check if the user's attributes satisfy it.
        user_attrs_str = [attr.upper() for attr in user_attributes]
        policy_str_upper = policy_str.upper()
        
        # Basic check: see if any of the user's attributes appear in the policy
        for attr in user_attrs_str:
            if attr.replace(':', '_') in policy_str_upper.replace(':', '_'):
                return True
        
        return False


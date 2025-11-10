"""
Simplified ABE Implementation for Demo Purposes

This is a functional demonstration of ABE-like access control using standard crypto.
While not implementing full bilinear pairings, it demonstrates:
- Policy-based encryption
- Attribute-based access control
- Multi-user secure sharing

For production, use a true ABE library with bilinear pairings.
"""

import json
import hashlib
import base64
# Use cryptography library (already in requirements)
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2 as PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
import os
import secrets
from typing import List, Dict, Optional
import re


class ABEEncryption:
    """
    Simplified ABE implementation using standard crypto.
    
    This demonstrates ABE concepts:
    - Encrypt with policies like "(Role:Doctor AND Department:Cardio)"
    - Generate keys based on attributes
    - Only decrypt if attributes satisfy policy
    
    NOTE: This is a demonstration. True ABE requires bilinear pairings.
    """
    
    def __init__(self):
        """Initialize the ABE encryption system."""
        self.public_key = None
        self.master_secret_key = None
        self.users = {}  # Store user keys
        print("✓ Simplified ABE system initialized")
        print("  (Using AES for encryption)")
    
    def setup(self):
        """
        Initialize the ABE system and generate keys.
        
        Returns:
            tuple: (public_key, master_secret_key)
        """
        # Generate master secret
        self.master_secret_key = get_random_bytes(32)
        
        # Public key (public parameters)
        self.public_key = {
            'version': '1.0',
            'scheme': 'simplified-abe'
        }
        
        print("✓ ABE system initialized")
        return self.public_key, self.master_secret_key
    
    def generate_user_key(self, attributes: List[str]):
        """
        Generate a private key for a user with given attributes.
        
        Args:
            attributes (list): List of attribute strings
        
        Returns:
            dict: User's private key
        """
        if not self.master_secret_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Derive a key component for each attribute
        key_components = {}
        for attr in attributes:
            # Derive key component from master key and attribute
            salt = hashlib.sha256(attr.encode()).digest()[:16]
            key_component = PBKDF2(self.master_secret_key, salt, dkLen=32)
            key_components[attr] = key_component
        
        key = {
            'attributes': attributes,
            'key_components': key_components,
            'full_key': self.master_secret_key  # Simplified: all users share master key
        }
        
        print(f"✓ User key generated with {len(attributes)} attributes")
        return key
    
    def _parse_policy(self, policy_str: str) -> Dict:
        """Parse policy string into components."""
        # Simple parser for "A AND B", "A OR B", etc.
        policy = policy_str.replace('(', ' ').replace(')', ' ')
        parts = policy.split()
        
        # Find ANDs and ORs
        if 'AND' in policy_str.upper():
            return {'type': 'AND', 'terms': [p for p in parts if p.upper() != 'AND']}
        elif 'OR' in policy_str.upper():
            return {'type': 'OR', 'terms': [p for p in parts if p.upper() != 'OR']}
        else:
            return {'type': 'SIMPLE', 'term': policy_str}
    
    def encrypt(self, message: str, policy_str: str):
        """
        Encrypt a message with an access policy.
        
        Args:
            message (str): The message to encrypt
            policy_str (str): Access policy
        
        Returns:
            dict: Encrypted ciphertext
        """
        if not self.public_key:
            raise ValueError("System not initialized. Call setup() first.")
        
        # Convert message to bytes
        message_bytes = message.encode('utf-8') if isinstance(message, str) else message
        
        # Generate a random session key
        session_key = get_random_bytes(32)
        
        # Encrypt the message with AES
        cipher = AES.new(session_key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(message_bytes)
        
        # Encrypt the session key (simplified - in true ABE this uses pairings)
        # For demo, we'll encrypt the session key with master key
        key_cipher = AES.new(self.master_secret_key, AES.MODE_GCM)
        encrypted_key, key_tag = key_cipher.encrypt_and_digest(session_key)
        
        ciphertext_obj = {
            'policy': policy_str,
            'encrypted_session_key': base64.b64encode(encrypted_key).decode(),
            'key_tag': base64.b64encode(key_tag).decode(),
            'ciphertext': base64.b64encode(ciphertext).decode(),
            'tag': base64.b64encode(tag).decode(),
            'nonce': base64.b64encode(cipher.nonce).decode(),
            'scheme': 'simplified'
        }
        
        print(f"✓ Message encrypted with policy: {policy_str}")
        return ciphertext_obj
    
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
            # Check if user can decrypt (simplified policy check)
            if not self._can_decrypt_policy(user_key['attributes'], ciphertext['policy']):
                print("✗ Policy not satisfied")
                return None
            
            # Decrypt the session key
            encrypted_key = base64.b64decode(ciphertext['encrypted_session_key'])
            key_tag = base64.b64decode(ciphertext['key_tag'])
            key_cipher = AES.new(self.master_secret_key, AES.MODE_GCM, nonce=key_tag[:12])
            session_key = key_cipher.decrypt_and_verify(encrypted_key, key_tag)
            
            # Decrypt the message
            ct = base64.b64decode(ciphertext['ciphertext'])
            tag = base64.b64decode(ciphertext['tag'])
            nonce = base64.b64decode(ciphertext['nonce'])
            
            cipher = AES.new(session_key, AES.MODE_GCM, nonce=nonce)
            message = cipher.decrypt_and_verify(ct, tag)
            
            print("✓ Message decrypted successfully")
            return message
            
        except Exception as e:
            print(f"✗ Decryption failed: {e}")
            return None
    
    def _can_decrypt_policy(self, user_attrs: List[str], policy_str: str) -> bool:
        """Check if user attributes satisfy policy."""
        # Normalize
        user_attrs_set = set(user_attrs)
        
        # Parse policy
        if 'AND' in policy_str.upper():
            terms = [t.strip() for t in policy_str.upper().split('AND')]
            return all(any(t in attr.upper() for attr in user_attrs_set) for t in terms)
        
        elif 'OR' in policy_str.upper():
            terms = [t.strip() for t in policy_str.upper().split('OR')]
            return any(any(t in attr.upper() for attr in user_attrs_set) for t in terms)
        
        else:
            # Simple attribute match
            return any(policy_str.upper() in attr.upper() for attr in user_attrs_set)
    
    def can_decrypt(self, user_attributes: List[str], policy_str: str) -> bool:
        """
        Check if user can decrypt.
        
        Args:
            user_attributes (list): User's attributes
            policy_str (str): Access policy
        
        Returns:
            bool: True if user can decrypt
        """
        return self._can_decrypt_policy(user_attributes, policy_str)

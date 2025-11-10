import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from phe import paillier

class HECrypto:
    """
    Homomorphic Encryption wrapper using Paillier cryptosystem.
    
    Supports:
    - Encrypted addition
    - Encrypted scalar multiplication
    - Privacy-preserving computation on encrypted data
    """
    
    def __init__(self, key_storage_path: Optional[str] = None):
        """Initialize the HE system with public and private keys."""
        self.key_storage_path = Path(key_storage_path) if key_storage_path else None
        if self.key_storage_path and self.key_storage_path.exists():
            self._load_keys()
            print("✓ Homomorphic Encryption initialized (Paillier, loaded keys)")
        else:
            self.public_key, self.private_key = paillier.generate_paillier_keypair()
            print("✓ Homomorphic Encryption initialized (Paillier)")
            if self.key_storage_path:
                self.key_storage_path.parent.mkdir(parents=True, exist_ok=True)
                self._save_keys()
    
    def encrypt_int(self, value: int) -> 'EncryptedNumber':
        """
        Encrypt an integer value.
        
        Args:
            value: Integer to encrypt
        
        Returns:
            EncryptedNumber object
        """
        encrypted = self.public_key.encrypt(value)
        print(f"✓ Encrypted integer: {value} -> EncryptedNumber")
        return encrypted
    
    def encrypt_float(self, value: float) -> 'EncryptedNumber':
        """
        Encrypt a float value.
        
        Args:
            value: Float to encrypt
        
        Returns:
            EncryptedNumber object
        """
        encrypted = self.public_key.encrypt(value)
        print(f"✓ Encrypted float: {value} -> EncryptedNumber")
        return encrypted
    
    def decrypt(self, encrypted_number: 'EncryptedNumber') -> float:
        """
        Decrypt an EncryptedNumber.
        
        Args:
            encrypted_number: EncryptedNumber to decrypt
        
        Returns:
            Decrypted value (float)
        """
        decrypted = self.private_key.decrypt(encrypted_number)
        return decrypted
    
    def add(self, encrypted_a: 'EncryptedNumber', encrypted_b: 'EncryptedNumber') -> 'EncryptedNumber':
        """
        Add two encrypted numbers homomorphically.
        
        Args:
            encrypted_a: First encrypted number
            encrypted_b: Second encrypted number
        
        Returns:
            EncryptedNumber (sum)
        """
        result = encrypted_a + encrypted_b
        print("✓ Homomorphic addition performed")
        return result
    
    def multiply(self, encrypted_a: 'EncryptedNumber', scalar: float) -> 'EncryptedNumber':
        """
        Multiply an encrypted number by a scalar.
        
        Args:
            encrypted_a: Encrypted number
            scalar: Plain scalar to multiply by
        
        Returns:
            EncryptedNumber (product)
        """
        result = encrypted_a * scalar
        print(f"✓ Homomorphic multiplication by {scalar} performed")
        return result
    
    def sum_encrypted_list(self, encrypted_list: List['EncryptedNumber']) -> 'EncryptedNumber':
        """
        Sum a list of encrypted numbers.
        
        Args:
            encrypted_list: List of EncryptedNumbers
        
        Returns:
            EncryptedNumber (sum)
        """
        result = sum(encrypted_list)
        print(f"✓ Sum of {len(encrypted_list)} encrypted values computed")
        return result
    
    def serialize_encrypted(self, encrypted: 'EncryptedNumber') -> Dict[str, Any]:
        """
        Serialize an EncryptedNumber for storage/transmission.
        
        Args:
            encrypted: EncryptedNumber to serialize
        
        Returns:
            Dictionary with serialized data
        """
        return {
            'ciphertext': str(encrypted.ciphertext()),
            'exponent': encrypted.exponent
        }
    
    def deserialize_encrypted(self, data: Dict[str, Any]) -> 'EncryptedNumber':
        """
        Deserialize an EncryptedNumber from storage/transmission.
        
        Args:
            data: Dictionary with serialized data
        
        Returns:
            EncryptedNumber object
        """
        from phe import EncryptedNumber
        return EncryptedNumber(
            self.public_key,
            int(data['ciphertext']),
            data['exponent']
        )
    
    def get_public_key(self) -> Dict[str, Any]:
        """Get public key for sharing."""
        return {
            'n': str(self.public_key.n)
        }

    def _save_keys(self) -> None:
        if not self.key_storage_path:
            return
        key_data = {
            'n': str(self.public_key.n),
            'p': str(self.private_key.p),
            'q': str(self.private_key.q)
        }
        with self.key_storage_path.open('w') as f:
            json.dump(key_data, f, indent=2)

    def _load_keys(self) -> None:
        if not self.key_storage_path:
            raise ValueError("Key storage path not set for loading Paillier keys")
        with self.key_storage_path.open('r') as f:
            key_data = json.load(f)
        n = int(key_data['n'])
        p = int(key_data['p'])
        q = int(key_data['q'])
        self.public_key = paillier.PaillierPublicKey(n)
        self.private_key = paillier.PaillierPrivateKey(self.public_key, p, q)



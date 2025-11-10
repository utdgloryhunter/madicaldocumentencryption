"""
Simple Blockchain Implementation for Audit Trail

This is a lightweight, educational blockchain for demonstration purposes.
For production, use a mature blockchain framework (Ethereum, Hyperledger, etc.).

Features:
- Blocks with transaction data
- Immutable audit trail
- Access event logging
- Persistent storage to disk
"""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


class Block:
    """Represents a single block in the blockchain."""
    
    def __init__(self, transactions: List[Dict[str, Any]], previous_hash: str, 
                 timestamp: Optional[str] = None, nonce: Optional[int] = None, 
                 hash_value: Optional[str] = None):
        """
        Initialize a block.
        
        Args:
            transactions: List of transaction data
            previous_hash: Hash of previous block
            timestamp: Optional timestamp (defaults to now)
            nonce: Optional nonce value
            hash_value: Optional hash value (for loading from disk)
        """
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.timestamp = timestamp or datetime.now().isoformat()
        self.nonce = nonce or 0
        self.hash = hash_value or self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate the hash of this block."""
        block_string = json.dumps({
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'nonce': self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int = 2):
        """
        Mine the block (proof of work).
        
        Args:
            difficulty: Number of leading zeros required
        """
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert block to dictionary."""
        return {
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'nonce': self.nonce,
            'hash': self.hash
        }


class AuditBlockchain:
    """
    Simple blockchain for audit trail of access events.
    
    Maintains an immutable record of all document access attempts,
    with timestamps and cryptographic verification.
    """
    
    def __init__(self, persist_path: Optional[str] = None):
        """
        Initialize the blockchain with genesis block.
        
        Args:
            persist_path: Path to save blockchain data (optional)
        """
        self.persist_path = persist_path or "data/blockchain.json"
        self.chain: List[Block] = []
        self.difficulty = 2
        
        # Try to load from disk, otherwise create genesis
        if self._load_from_disk():
            print(f"✓ Loaded blockchain from {self.persist_path}")
        else:
            self.chain = [self._create_genesis_block()]
            self._save_to_disk()
            print(f"✓ Created new blockchain")
    
    def _create_genesis_block(self) -> Block:
        """Create the first block in the chain."""
        return Block([{'type': 'genesis', 'message': 'Audit blockchain initialized'}], "0")
    
    def add_transaction(self, transaction: Dict[str, Any]) -> None:
        """
        Add a transaction to the pending transactions.
        
        Args:
            transaction: Transaction data to add
        """
        block = Block([transaction], self.get_latest_block().hash)
        block.mine_block(self.difficulty)
        self.chain.append(block)
        self._save_to_disk()  # Persist after each transaction
        print(f"✓ Transaction added to blockchain")
    
    def log_access_event(
        self,
        event_type: str,
        user_id: str,
        document_id: str,
        hospital_id: str,
        authorized: bool,
        policy: Optional[str] = None
    ) -> None:
        """
        Log an access event to the blockchain.
        
        Args:
            event_type: Type of event ('access', 'encrypt', 'decrypt', 'upload')
            user_id: User identifier
            document_id: Document identifier
            hospital_id: Hospital identifier
            authorized: Whether access was granted
            policy: Access policy if applicable
        """
        transaction = {
            'type': 'access_event',
            'event_type': event_type,
            'user_id': user_id,
            'document_id': document_id,
            'hospital_id': hospital_id,
            'authorized': authorized,
            'policy': policy,
            'timestamp': datetime.now().isoformat()
        }
        self.add_transaction(transaction)
    
    def get_latest_block(self) -> Block:
        """Get the most recent block."""
        return self.chain[-1]
    
    def is_valid(self) -> bool:
        """
        Validate the blockchain integrity.
        
        Returns:
            True if blockchain is valid
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Check if current block's hash is valid
            if current_block.hash != current_block.calculate_hash():
                print(f"✗ Invalid hash at block {i}")
                return False
            
            # Check if previous hash matches
            if current_block.previous_hash != previous_block.hash:
                print(f"✗ Invalid previous hash at block {i}")
                return False
        
        return True
    
    def get_audit_trail(self) -> List[Dict[str, Any]]:
        """
        Get all access events from the blockchain.
        
        Returns:
            List of access events
        """
        events = []
        for block in self.chain[1:]:  # Skip genesis block
            for transaction in block.transactions:
                if transaction.get('type') == 'access_event':
                    events.append(transaction.copy())
        return events
    
    def get_chain_data(self) -> List[Dict[str, Any]]:
        """Get entire blockchain as serializable data."""
        return [block.to_dict() for block in self.chain]
    
    def print_chain(self) -> None:
        """Print the blockchain (for debugging)."""
        print("\n" + "="*60)
        print("BLOCKCHAIN AUDIT TRAIL")
        print("="*60)
        for i, block in enumerate(self.chain):
            print(f"\nBlock {i}:")
            print(f"  Hash: {block.hash[:20]}...")
            print(f"  Previous: {block.previous_hash[:20]}...")
            print(f"  Transactions: {len(block.transactions)}")
            for j, tx in enumerate(block.transactions):
                print(f"    [{j}] {tx}")
        print("="*60 + "\n")
    
    def _save_to_disk(self) -> None:
        """Save blockchain to disk."""
        try:
            # Create directory if it doesn't exist
            Path(self.persist_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Save chain data
            chain_data = self.get_chain_data()
            with open(self.persist_path, 'w') as f:
                json.dump(chain_data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save blockchain: {e}")
    
    def _load_from_disk(self) -> bool:
        """Load blockchain from disk.
        
        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            if not os.path.exists(self.persist_path):
                return False
            
            with open(self.persist_path, 'r') as f:
                chain_data = json.load(f)
            
            # Reconstruct blocks
            self.chain = []
            for block_data in chain_data:
                block = Block(
                    transactions=block_data['transactions'],
                    previous_hash=block_data['previous_hash'],
                    timestamp=block_data['timestamp'],
                    nonce=block_data['nonce'],
                    hash_value=block_data['hash']
                )
                self.chain.append(block)
            
            return True
        except Exception as e:
            print(f"⚠️ Could not load blockchain: {e}")
            return False



from blockchain.simple_blockchain import AuditBlockchain


def main():
    """Demo: Blockchain audit trail for access events."""
    print("=== Blockchain Audit Trail Demo ===\n")
    
    # Initialize blockchain
    blockchain = AuditBlockchain()
    
    # Log various access events
    print("--- Logging Access Events ---")
    
    # Event 1: Authorized access
    blockchain.log_access_event(
        event_type='decrypt',
        user_id='DOC001',
        document_id='doc_12345',
        hospital_id='HOSP001',
        authorized=True,
        policy='(Role:Doctor AND Department:Cardiology)'
    )
    
    # Event 2: Unauthorized access attempt
    blockchain.log_access_event(
        event_type='decrypt',
        user_id='NUR001',
        document_id='doc_12345',
        hospital_id='HOSP001',
        authorized=False,
        policy='(Role:Doctor AND Department:Cardiology)'
    )
    
    # Event 3: Document upload
    blockchain.log_access_event(
        event_type='upload',
        user_id='DOC001',
        document_id='doc_67890',
        hospital_id='HOSP001',
        authorized=True,
        policy='Role:Doctor'
    )
    
    # Event 4: Cross-hospital access
    blockchain.log_access_event(
        event_type='access',
        user_id='DOC002',
        document_id='doc_12345',
        hospital_id='HOSP002',
        authorized=True,
        policy='(Role:Doctor AND Department:Cardiology) OR Clearance:5'
    )
    
    # Validate blockchain
    print("\n--- Validating Blockchain ---")
    is_valid = blockchain.is_valid()
    print(f"Blockchain valid: {is_valid}")
    
    # Get audit trail
    print("\n--- Audit Trail ---")
    events = blockchain.get_audit_trail()
    print(f"Total events logged: {len(events)}")
    for i, event in enumerate(events, 1):
        status = "✓ Granted" if event['authorized'] else "✗ Denied"
        print(f"{i}. {status} | User: {event['user_id']} | Doc: {event['document_id']} | {event['event_type']}")
    
    # Show blockchain structure
    print("\n--- Blockchain Structure ---")
    print(f"Blocks: {len(blockchain.chain)}")
    print(f"Latest hash: {blockchain.get_latest_block().hash[:30]}...")
    
    # Demonstrate immutability
    print("\n--- Immutability Test ---")
    print("Attempting to tamper with block 1...")
    original_hash = blockchain.chain[1].hash
    blockchain.chain[1].transactions[0]['user_id'] = 'HACKER'
    tampered_hash = blockchain.chain[1].calculate_hash()
    
    print(f"Original hash:  {original_hash[:30]}...")
    print(f"Tampered hash:  {tampered_hash[:30]}...")
    print(f"Validation fails: {not blockchain.is_valid()}")
    
    # Restore original
    blockchain.chain[1].transactions[0]['user_id'] = 'DOC001'
    blockchain.chain[1].hash = original_hash
    
    print("\n✓ Blockchain audit trail demo completed successfully!")
    print("✓ Immutable record of all access events maintained")


if __name__ == "__main__":
    main()



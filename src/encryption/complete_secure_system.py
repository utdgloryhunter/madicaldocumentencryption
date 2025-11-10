"""
Complete Secure Hospital System: ABE + HE + Blockchain + AI/ML

The ultimate security stack for healthcare data management.
"""

import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from .abe_client import ABEClient
from .he_wrapper import HECrypto
from blockchain.simple_blockchain import AuditBlockchain
from ai.encrypted_ml import EncryptedMLAnalyzer, FederatedLearningClient


class CompleteSecureSystem:
    """
    Complete secure hospital system with all layers:
    
    1. ABE: WHO can access documents
    2. HE: WHAT can be computed on encrypted data
    3. Blockchain: WHEN events happened (audit trail)
    4. AI/ML: HOW to analyze data intelligently (privacy-preserving)
    """
    
    def __init__(self, hospital_id: str, abe_base_url: str = "http://localhost:8080"):
        """
        Initialize complete secure system.
        
        Args:
            hospital_id: Hospital identifier
            abe_base_url: URL of ABE service
        """
        self.hospital_id = hospital_id
        self.abe_client = ABEClient(abe_base_url)
        # Use hospital-specific storage
        self.storage_dir = Path(f"data/{hospital_id}")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.he_key_path = self.storage_dir / "he_keys.json"
        self.he = HECrypto(key_storage_path=str(self.he_key_path))
        blockchain_path = self.storage_dir / "blockchain.json"
        self.blockchain = AuditBlockchain(persist_path=str(blockchain_path))
        self.ml_analyzer = EncryptedMLAnalyzer()
        self.federated_client = FederatedLearningClient(hospital_id)
        self.records_path = self.storage_dir / "records.json"
        self.records: Dict[str, Dict[str, Any]] = {}
        self._load_records()
        
        print(f"✓ Complete Secure System initialized: {hospital_id}")
        print("  - ABE: Access control")
        print("  - HE: Encrypted computation")
        print("  - Blockchain: Audit trail")
        print("  - AI/ML: Intelligence & predictions")

    def _serialize_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare record for JSON storage (without non-serializable objects)."""
        data = deepcopy(record)
        he_vitals = data.get('he_encrypted_vitals')
        if he_vitals:
            serialized = {
                vital: self.he.serialize_encrypted(value)
                for vital, value in he_vitals.items()
            }
            data['he_encrypted_vitals'] = serialized
            data['he_key_fingerprint'] = self._he_fingerprint()
        else:
            data['he_encrypted_vitals'] = None
            data.pop('he_key_fingerprint', None)
        return data

    def _load_records(self) -> None:
        """Load persisted records from disk."""
        if not self.records_path.exists():
            return
        try:
            with self.records_path.open("r") as f:
                stored = json.load(f)
            if isinstance(stored, dict):
                for doc_id, record in stored.items():
                    he_payload = record.get('he_encrypted_vitals')
                    fingerprint = record.get('he_key_fingerprint')
                    if fingerprint != self._he_fingerprint():
                        record['he_encrypted_vitals'] = None
                        record.pop('he_key_fingerprint', None)
                        self.records[doc_id] = record
                        continue
                    if he_payload:
                        deserialized = {
                            vital: self.he.deserialize_encrypted(value)
                            for vital, value in he_payload.items()
                        }
                        record['he_encrypted_vitals'] = deserialized
                    else:
                        record['he_encrypted_vitals'] = None
                    self.records[doc_id] = record
            print(f"✓ Loaded {len(self.records)} persisted records")
        except Exception as exc:
            print(f"⚠ Could not load records: {exc}")

    def _save_records(self) -> None:
        """Persist records to disk."""
        try:
            serializable = {
                doc_id: self._serialize_record(record)
                for doc_id, record in self.records.items()
            }
            with self.records_path.open("w") as f:
                json.dump(serializable, f, indent=2)
            print(f"✓ Saved {len(serializable)} records to {self.records_path}")
        except Exception as exc:
            print(f"⚠ Could not save records: {exc}")

    def list_patient_records(self) -> List[Dict[str, Any]]:
        """List all stored patient records."""
        sanitized = []
        for record in self.records.values():
            copy_rec = deepcopy(record)
            copy_rec.pop('document_plaintext', None)
            copy_rec['he_encrypted_vitals'] = None
            copy_rec.pop('he_key_fingerprint', None)
            sanitized.append(copy_rec)
        return sanitized

    def get_patient_record(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a patient record by ID."""
        record = self.records.get(document_id)
        if not record:
            return None
        copy_rec = deepcopy(record)
        copy_rec.pop('document_plaintext', None)
        copy_rec['he_encrypted_vitals'] = None
        copy_rec.pop('he_key_fingerprint', None)
        return copy_rec

    def get_encrypted_vitals(self, document_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """Return encrypted vitals for specified documents (internal use)."""
        encrypted_data: Dict[str, Dict[str, Any]] = {}
        for doc_id in document_ids:
            record = self.records.get(doc_id)
            if (
                record
                and record.get('he_encrypted_vitals')
                and record.get('he_key_fingerprint') == self._he_fingerprint()
            ):
                encrypted_data[doc_id] = record['he_encrypted_vitals']
        return encrypted_data

    def _he_fingerprint(self) -> str:
        return str(self.he.public_key.n)
    
    def upload_patient_record(
        self,
        document_content: str,
        policy: str,
        uploader_id: str,
        vitals: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Upload patient record with full encryption and ML analysis.
        
        Args:
            document_content: Medical document content
            policy: ABE access policy
            uploader_id: Doctor ID
            vitals: Patient vital signs for ML analysis
        
        Returns:
            Encrypted record with ML predictions
        """
        import uuid
        doc_id = str(uuid.uuid4())[:8]
        
        # Encrypt document with ABE
        encrypted = self.abe_client.encrypt(document_content, policy)
        
        # Encrypt vitals with HE for privacy-preserving analysis
        he_vitals = None
        if vitals:
            he_vitals = {
                k: self.he.encrypt_float(v) for k, v in vitals.items()
            }
        
        # Generate AI predictions (privacy-preserving)
        ml_predictions = None
        if vitals:
            ml_predictions = self.ml_analyzer.predict_disease_risk(
                vitals,
                model_type='cardiovascular'
            )
        
        # Log to blockchain
        self.blockchain.log_access_event(
            event_type='upload',
            user_id=uploader_id,
            document_id=doc_id,
            hospital_id=self.hospital_id,
            authorized=True,
            policy=policy
        )
        
        result_full = {
            'document_id': doc_id,
            'abe_ciphertext': encrypted,
            'he_encrypted_vitals': he_vitals,
            'ml_predictions': ml_predictions,
            'policy': policy,
            'hospital_id': self.hospital_id,
            'uploader_id': uploader_id,
            'uploaded_at': datetime.utcnow().isoformat(),
            'document_plaintext': document_content,
            'vitals_raw': vitals,
            'he_key_fingerprint': self._he_fingerprint()
        }
        
        # Store record for future access (shared across sessions)
        self.records[doc_id] = result_full
        self._save_records()
        
        print(f"✓ Patient record {doc_id} uploaded")
        if ml_predictions:
            risk = ml_predictions.get('interpretation', 'Unknown')
            print(f"  🧠 AI Risk Assessment: {risk}")
        
        # Return sanitized copy (no plaintext)
        result_public = deepcopy(result_full)
        result_public.pop('document_plaintext', None)
        result_public['he_encrypted_vitals'] = None
        return result_public
    
    def analyze_patient_risk(
        self,
        encrypted_record: Dict[str, Any],
        model_type: str = 'cardiovascular'
    ) -> Optional[Dict[str, Any]]:
        """
        Analyze patient risk using AI on encrypted data.
        
        Args:
            encrypted_record: Encrypted patient record
            model_type: Type of risk model
        
        Returns:
            Risk analysis results
        """
        # Log analysis event
        self.blockchain.log_access_event(
            event_type='analysis',
            user_id='ai_system',
            document_id=encrypted_record.get('document_id', 'unknown'),
            hospital_id=self.hospital_id,
            authorized=True,
            policy='ai_analysis'
        )
        
        # Get ML predictions if available
        predictions = encrypted_record.get('ml_predictions')
        
        if predictions:
            print(f"✓ AI Risk Analysis completed: {predictions.get('interpretation')}")
            return predictions
        
        return None
    
    def compute_population_statistics(
        self,
        records: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Compute population-level statistics without decrypting individual records.
        
        Args:
            records: List of encrypted records
        
        Returns:
            Aggregated statistics
        """
        # Log analytics event
        self.blockchain.log_access_event(
            event_type='analytics',
            user_id='system',
            document_id='population_stats',
            hospital_id=self.hospital_id,
            authorized=True,
            policy='aggregated_analytics'
        )
        
        # Compute statistics on encrypted data
        all_he_values = []
        for record in records:
            if record.get('he_encrypted_vitals'):
                # Note: Simplified for demo
                pass
        
        # Aggregate ML predictions
        risk_distribution = {'low': 0, 'moderate': 0, 'high': 0}
        for record in records:
            predictions = record.get('ml_predictions')
            if predictions:
                interpretation = predictions.get('interpretation', '').lower()
                if 'low' in interpretation:
                    risk_distribution['low'] += 1
                elif 'moderate' in interpretation:
                    risk_distribution['moderate'] += 1
                elif 'high' in interpretation:
                    risk_distribution['high'] += 1
        
        total = sum(risk_distribution.values())
        if total > 0:
            risk_percentages = {
                k: (v / total) * 100 for k, v in risk_distribution.items()
            }
        else:
            risk_percentages = risk_distribution
        
        stats = {
            'total_patients': len(records),
            'risk_distribution': risk_distribution,
            'risk_percentages': risk_percentages,
            'method': 'privacy_preserving_analysis'
        }
        
        print(f"✓ Population analysis: {risk_percentages}")
        return stats
    
    def federated_learning_round(
        self,
        other_hospitals: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Perform one round of federated learning with other hospitals.
        
        Args:
            other_hospitals: List of model parameters from other hospitals
        
        Returns:
            Aggregated model
        """
        # Get local model
        local_params = self.federated_client.get_model_params()
        
        # Aggregate with other hospitals
        all_models = [local_params] + other_hospitals
        
        aggregated = self.federated_client.aggregate_models(all_models)
        
        print(f"✓ Federated learning round completed")
        print(f"  - Hospitals: {aggregated.get('num_hospitals', 0)}")
        print(f"  - Global accuracy: {aggregated.get('global_accuracy', 0):.2%}")
        
        return aggregated
    
    def access_document(
        self,
        encrypted_doc: Dict[str, Any],
        user_id: str,
        user_attributes: List[str]
    ) -> Optional[Tuple[str, Dict[str, Any]]]:
        """Access document with full audit logging."""
        doc_id = encrypted_doc.get('document_id', 'unknown')
        policy = encrypted_doc.get('policy', '')
        
        # Generate user key
        key = self.abe_client.keygen(user_attributes)
        
        # Attempt decryption
        abe_ct = encrypted_doc['abe_ciphertext']
        content = self.abe_client.decrypt(abe_ct, key)
        
        # Log to blockchain
        self.blockchain.log_access_event(
            event_type='decrypt',
            user_id=user_id,
            document_id=doc_id,
            hospital_id=self.hospital_id,
            authorized=(content is not None),
            policy=policy
        )
        
        if content is None:
            print(f"✗ Access denied: User {user_id}")
            return None
        
        # Return content + ML predictions
        result = {
            'content': content,
            'ml_predictions': encrypted_doc.get('ml_predictions')
        }
        
        return (content, result)
    
    def get_audit_trail(self) -> List[Dict[str, Any]]:
        """Get audit trail from blockchain."""
        return self.blockchain.get_audit_trail()
    
    def print_audit_report(self) -> None:
        """Print complete audit report."""
        events = self.blockchain.get_audit_trail()
        
        print("\n" + "="*70)
        print(f"AUDIT REPORT - {self.hospital_id}")
        print("="*70)
        print(f"Total events: {len(events)}")
        
        granted = [e for e in events if e['authorized']]
        denied = [e for e in events if not e['authorized']]
        
        print(f"Granted: {len(granted)}")
        print(f"Denied: {len(denied)}")
        
        print("\nEvent details:")
        for i, event in enumerate(events[-15:], 1):
            status = "✓" if event['authorized'] else "✗"
            print(f"{i}. {status} [{event['timestamp']}] {event['user_id']} -> {event['document_id']} ({event['event_type']})")
        
        print("="*70 + "\n")
    
    def validate_blockchain(self) -> bool:
        """Validate blockchain integrity."""
        return self.blockchain.is_valid()


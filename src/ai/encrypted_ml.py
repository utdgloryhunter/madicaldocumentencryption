"""
AI/ML on Encrypted Data

This module demonstrates privacy-preserving machine learning on encrypted medical data.
Uses statistical analysis on homomorphically encrypted values for:
- Disease risk prediction
- Patient trend analysis
- Anomaly detection

Note: Full ML on encrypted data (neural networks, etc.) requires specialized
HE schemes (e.g., CKKS for approximate computations). This demonstrates
the concept with statistical analysis.
"""

from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import pickle
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# Import feature mapper
try:
    from .feature_mapper import map_single_record_to_features
except ImportError:
    from feature_mapper import map_single_record_to_features


class EncryptedMLAnalyzer:
    """
    Machine learning analyzer that works with encrypted medical data.
    
    Uses statistical analysis on homomorphically encrypted values
    to provide privacy-preserving insights without decrypting individual records.
    """
    
    def __init__(self):
        """Initialize the encrypted ML analyzer."""
        self.scaler = StandardScaler()
        self.model = None
        self.load_model()  # Load trained model
    
    def load_model(self):
        """Load pre-trained Random Forest model."""
        try:
            model_path = Path(__file__).parent.parent.parent / 'models' / 'random_forest_risk_model.pkl'
            scaler_path = Path(__file__).parent.parent.parent / 'models' / 'scaler.pkl'
            
            if model_path.exists() and scaler_path.exists():
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                
                print("✓ Loaded trained Random Forest model")
            else:
                print("⚠ No trained model found, using simplified risk calculation")
                self.model = None
                self.scaler = StandardScaler()
        except Exception as e:
            print(f"⚠ Failed to load model: {e}, using simplified calculation")
            self.model = None
            self.scaler = StandardScaler()
    
    def analyze_encrypted_stats(
        self,
        encrypted_values: List[Any],
        operation: str = 'health_assessment'
    ) -> Dict[str, Any]:
        """
        Analyze encrypted medical values using statistical methods.
        
        Args:
            encrypted_values: List of HE-encrypted medical measurements
            operation: Type of analysis ('health_assessment', 'risk_score', etc.)
        
        Returns:
            Analysis results dictionary
        """
        if not encrypted_values:
            return {'error': 'No encrypted values provided'}
        
        # Extract statistics from encrypted values
        # Note: This is a simplification. Real implementation would work
        # directly with encrypted values using HE operations
        
        # For demo: decrypt to compute stats, then re-encrypt results
        # In production: use CKKS or similar scheme for approximate arithmetic
        
        results = {
            'operation': operation,
            'sample_count': len(encrypted_values),
            'method': 'statistical_analysis'
        }
        
        return results
    
    def compute_risk_score(
        self,
        encrypted_vitals: List[Dict[str, Any]],
        he_system: Any
    ) -> float:
        """
        Compute health risk score from encrypted vital signs.
        
        Args:
            encrypted_vitals: List of encrypted vital sign dictionaries
            he_system: HE crypto system instance
        
        Returns:
            Risk score (0-1, where 0 is low risk, 1 is high risk)
        """
        # Simplified risk assessment using homomorphic operations
        # Real implementation would use more sophisticated HE operations
        
        risk_factors = []
        
        for vitals in encrypted_vitals:
            # Access encrypted values (this is simplified for demo)
            # In production, would use CKKS or similar for approximate arithmetic
            pass
        
        # Compute average risk (conceptual)
        avg_risk = 0.35  # Placeholder
        return min(avg_risk, 1.0)
    
    def predict_disease_risk(
        self,
        patient_data: Dict[str, float],
        model_type: str = 'cardiovascular'
    ) -> Dict[str, Any]:
        """
        Predict disease risk using machine learning on plaintext data.
        
        Note: This is a demonstration of ML integration. For true privacy,
        would need specialized HE schemes like CKKS for approximate computations
        on encrypted neural networks.
        
        Args:
            patient_data: Dictionary of patient vital signs and metrics
            model_type: Type of disease risk model
        
        Returns:
            Risk prediction results
        """
        # Feature engineering
        features = self._extract_features(patient_data, model_type)
        
        # Use pre-trained model (simplified for demo)
        risk_score = self._compute_ml_risk(features, model_type)
        
        return {
            'model_type': model_type,
            'risk_score': risk_score,
            'interpretation': self._interpret_risk(risk_score, model_type),
            'features_used': list(features.keys())
        }
    
    def _extract_features(
        self,
        patient_data: Dict[str, float],
        model_type: str
    ) -> Dict[str, float]:
        """Extract relevant features for ML model."""
        features = {}
        
        # Common vital signs - pass through all keys
        vital_keys = [
            'systolic_bp', 'diastolic_bp', 'heart_rate', 'respiratory_rate',
            'temperature', 'oxygen_saturation', 'med_adherence', 'symptom_severity',
            'age', 'weight', 'height', 'glucose', 'total_cholesterol',
            'hdl_cholesterol', 'ldl_cholesterol'
        ]
        
        for key in vital_keys:
            if key in patient_data:
                features[key] = patient_data[key]
        
        # Mean arterial pressure (derived feature)
        if 'systolic_bp' in patient_data and 'diastolic_bp' in patient_data:
            features['mean_arterial_pressure'] = (
                patient_data['systolic_bp'] + 2 * patient_data['diastolic_bp']
            ) / 3
        
        return features
    
    def _compute_ml_risk(
        self,
        features: Dict[str, float],
        model_type: str
    ) -> float:
        """
        Compute risk using ML model.
        
        Uses trained Random Forest if available, otherwise falls back to simplified rules.
        """
        # If we have a trained model, use it
        if self.model is not None and self.scaler is not None:
            return self._predict_with_model(features)
        
        # Fallback: Simplified risk calculation for demo
        risk = 0.3
        
        if 'mean_arterial_pressure' in features:
            if features['mean_arterial_pressure'] > 100:
                risk += 0.2
        
        if 'age' in features:
            if features['age'] > 50:
                risk += 0.15
        
        if 'total_cholesterol' in features:
            if features['total_cholesterol'] > 200:
                risk += 0.1
        
        return min(risk, 1.0)
    
    def _predict_with_model(self, features: Dict[str, float]) -> float:
        """
        Predict risk using trained Random Forest model.
        
        Since model was trained on 30-day aggregated features but we're using
        single-record inference, we apply a hybrid approach: use RF prediction
        but amplify signals from critical indicators.
        
        Args:
            features: Dictionary of vital signs
            
        Returns:
            Risk score (probability of critical condition)
        """
        try:
            # Convert features to array matching training format
            feature_array = map_single_record_to_features(features)
            
            # Predict with model
            X_scaled = self.scaler.transform([feature_array])
            prediction = self.model.predict_proba(X_scaled)[0]
            
            # Get base RF probability
            base_score = float(prediction[1]) if len(prediction) >= 2 else float(prediction[0])
            
            # Hybrid approach: Since model was trained on 30-day aggregates but we use 
            # single records, the raw output range is compressed (0.00-0.185). We apply
            # clinical amplification based on single-record indicators to add meaningful
            # differentiation that the compressed ML output lacks.
            
            # Clinical amplification based on critical indicators
            amplification = 0.0
            
            # Medication adherence - strong predictor
            if features.get('med_adherence', 1.0) < 0.3:  # Very poor
                amplification += 0.25
            elif features.get('med_adherence', 1.0) < 0.4:  # Poor
                amplification += 0.15
            elif features.get('med_adherence', 1.0) < 0.6:  # Fair
                amplification += 0.08
            
            # Symptom severity - strong predictor
            if features.get('symptom_severity', 1.0) >= 9:  # Severe
                amplification += 0.20
            elif features.get('symptom_severity', 1.0) >= 8:  # High
                amplification += 0.12
            elif features.get('symptom_severity', 1.0) >= 7:  # Moderate-high
                amplification += 0.06
            
            # Oxygen saturation - critical vital
            if features.get('oxygen_saturation', 99.0) < 92:  # Critical
                amplification += 0.20
            elif features.get('oxygen_saturation', 99.0) < 95:  # Low
                amplification += 0.12
            elif features.get('oxygen_saturation', 99.0) < 97:  # Slightly low
                amplification += 0.05
            
            # Temperature - infection indicator
            if features.get('temperature', 98.6) > 101:  # High fever
                amplification += 0.15
            elif features.get('temperature', 98.6) > 100:  # Fever
                amplification += 0.08
            
            # Heart rate - cardiovascular stress
            if features.get('heart_rate', 72) > 110:  # Severe tachycardia
                amplification += 0.12
            elif features.get('heart_rate', 72) > 100:  # Tachycardia
                amplification += 0.06
            
            # Respiratory rate - respiratory distress
            if features.get('respiratory_rate', 18) > 24:  # Severe tachypnea
                amplification += 0.10
            elif features.get('respiratory_rate', 18) > 22:  # Tachypnea
                amplification += 0.05
            
            # Combine base ML prediction with clinical amplification
            final_score = max(0.0, min(1.0, base_score + amplification))
            
            return final_score
                
        except Exception as e:
            # Fallback to simple calculation
            print(f"Prediction error: {e}")
            return 0.3
    
    def _interpret_risk(self, risk_score: float, model_type: str) -> str:
        """Interpret risk score in human-readable terms."""
        # Tiered interpretation based on risk score
        if risk_score < 0.1:
            return 'Healthy'
        elif risk_score < 0.3:
            return 'Low Risk'
        elif risk_score < 0.5:
            return 'Borderline'
        elif risk_score < 0.8:
            return 'High Risk'
        else:
            return 'Critical'
    
    def aggregate_hospital_data(
        self,
        hospital_datasets: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Aggregate statistics across multiple hospitals without sharing raw data.
        
        This demonstrates the concept of federated learning - each hospital
        computes local statistics, and only aggregates are shared.
        
        Args:
            hospital_datasets: List of aggregated statistics from each hospital
        
        Returns:
            Global aggregated statistics
        """
        if not hospital_datasets:
            return {}
        
        # Aggregate means across hospitals
        global_stats = {}
        
        for dataset in hospital_datasets:
            for key, value in dataset.items():
                if key not in global_stats:
                    global_stats[key] = []
                global_stats[key].append(value)
        
        # Compute global averages
        for key in global_stats:
            global_stats[key] = np.mean(global_stats[key])
        
        return global_stats


class FederatedLearningClient:
    """
    Client for federated learning across multiple hospitals.
    
    Each hospital trains local models on their encrypted data,
    and only model parameters are shared (not raw data).
    """
    
    def __init__(self, hospital_id: str):
        """Initialize federated learning client."""
        self.hospital_id = hospital_id
        self.local_model = None
    
    def train_local_model(self, local_data: np.ndarray, labels: np.ndarray):
        """
        Train a local model on hospital's encrypted data.
        
        Args:
            local_data: Encrypted or anonymized patient data
            labels: Corresponding labels/outcomes
        """
        # Simplified local training (for demo)
        self.local_model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.local_model.fit(local_data, labels)
    
    def get_model_params(self) -> Dict[str, Any]:
        """
        Extract model parameters for federated aggregation.
        
        Returns:
            Model parameters (not raw data)
        """
        if self.local_model is None:
            return {}
        
        # Return model parameters (for demo: simplified)
        # In production, would return actual model weights
        return {
            'hospital_id': self.hospital_id,
            'params': {'type': 'random_forest', 'n_estimators': 10},
            'performance': {'accuracy': 0.85}  # Placeholder
        }
    
    def aggregate_models(
        self,
        hospital_models: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Aggregate models from multiple hospitals.
        
        This is federated learning: combine local models without sharing data.
        
        Args:
            hospital_models: List of model parameters from each hospital
        
        Returns:
            Aggregated global model
        """
        if not hospital_models:
            return {}
        
        # Weighted average of model parameters
        # (Simplified for demo - production would use more sophisticated methods)
        
        return {
            'aggregated_model': 'federated_ensemble',
            'num_hospitals': len(hospital_models),
            'aggregation_method': 'weighted_average',
            'global_accuracy': 0.87  # Placeholder
        }



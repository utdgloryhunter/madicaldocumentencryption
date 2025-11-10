"""
Train Random Forest Model for Cardiovascular Risk Prediction

Uses aggregated patient data to train a classifier for critical condition progression.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import pickle
import json
from pathlib import Path
from datetime import datetime
from typing import Tuple


class ModelTrainer:
    """Train and evaluate Random Forest model for disease progression prediction."""
    
    def __init__(self, model_dir: str = None):
        """
        Initialize model trainer.
        
        Args:
            model_dir: Directory to save trained models
        """
        if model_dir is None:
            base_dir = Path(__file__).parent.parent.parent
            model_dir = base_dir / 'models'
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.scaler = StandardScaler()
        
    def load_data(self, processed_csv_path: str) -> Tuple[np.ndarray, np.ndarray, list]:
        """
        Load and prepare data for training.
        
        Args:
            processed_csv_path: Path to processed aggregated data
            
        Returns:
            X: Feature matrix
            y: Target labels
            feature_names: List of feature names
        """
        print("Loading processed dataset...")
        df = pd.read_csv(processed_csv_path)
        
        # Separate features and target
        feature_cols = [col for col in df.columns 
                       if col not in ['patient_id', 'progressed_to_critical']]
        
        X = df[feature_cols].values
        y = df['progressed_to_critical'].values
        
        print(f"Dataset shape: {X.shape}")
        print(f"Features: {len(feature_cols)}")
        print(f"Class distribution: {np.bincount(y)}")
        
        return X, y, feature_cols
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_test: np.ndarray = None, y_test: np.ndarray = None):
        """
        Train the Random Forest model.
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_test: Optional test features for evaluation
            y_test: Optional test labels for evaluation
        """
        print("\nTraining Random Forest model...")
        print("Parameters:")
        print("  - n_estimators: 200")
        print("  - max_depth: 15")
        print("  - random_state: 42")
        
        # Normalize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate on training set
        train_pred = self.model.predict(X_train_scaled)
        train_acc = accuracy_score(y_train, train_pred)
        print(f"\nTraining accuracy: {train_acc:.4f}")
        
        # Evaluate on test set if provided
        if X_test is not None and y_test is not None:
            X_test_scaled = self.scaler.transform(X_test)
            test_pred = self.model.predict(X_test_scaled)
            
            test_acc = accuracy_score(y_test, test_pred)
            test_precision = precision_score(y_test, test_pred, average='weighted')
            test_recall = recall_score(y_test, test_pred, average='weighted')
            test_f1 = f1_score(y_test, test_pred, average='weighted')
            
            print(f"\nTest set performance:")
            print(f"  Accuracy:  {test_acc:.4f}")
            print(f"  Precision: {test_precision:.4f}")
            print(f"  Recall:    {test_recall:.4f}")
            print(f"  F1-score:  {test_f1:.4f}")
            
            print("\nDetailed classification report:")
            print(classification_report(y_test, test_pred, 
                  target_names=['Non-Critical', 'Critical']))
            
            return {
                'accuracy': float(test_acc),
                'precision': float(test_precision),
                'recall': float(test_recall),
                'f1_score': float(test_f1)
            }
        
        return {}
    
    def save_model(self, metadata: dict = None):
        """
        Save trained model and scaler.
        
        Args:
            metadata: Additional metadata to save
        """
        model_path = self.model_dir / 'random_forest_risk_model.pkl'
        scaler_path = self.model_dir / 'scaler.pkl'
        
        # Save model
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"Model saved to: {model_path}")
        
        # Save scaler
        with open(scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"Scaler saved to: {scaler_path}")
        
        # Save metadata
        if metadata is None:
            metadata = {}
        
        metadata['training_date'] = datetime.now().isoformat()
        metadata['model_type'] = 'RandomForestClassifier'
        metadata['n_estimators'] = 200
        metadata['max_depth'] = 15
        
        info_path = self.model_dir / 'model_info.json'
        with open(info_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"Metadata saved to: {info_path}")
    
    def load_model(self):
        """Load previously trained model and scaler."""
        model_path = self.model_dir / 'random_forest_risk_model.pkl'
        scaler_path = self.model_dir / 'scaler.pkl'
        
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
        
        print(f"Model loaded from: {model_path}")
        return self


def main():
    """Main training pipeline."""
    print("="*70)
    print("  RANDOM FOREST TRAINING PIPELINE")
    print("="*70)
    
    # Paths
    base_dir = Path(__file__).parent.parent.parent
    processed_data = base_dir / 'data' / 'ml_training' / 'processed' / 'aggregated_patients.csv'
    
    # Initialize trainer
    trainer = ModelTrainer()
    
    # Load data
    X, y, feature_names = trainer.load_data(str(processed_data))
    
    # Split data
    print("\nSplitting data (70% train, 30% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Train model
    metrics = trainer.train(X_train, y_train, X_test, y_test)
    
    # Save model
    trainer.save_model(metrics)
    
    print("\n" + "="*70)
    print("✅ TRAINING COMPLETE!")
    print("="*70)
    print("\nModel files saved in models/ directory:")
    print("  - random_forest_risk_model.pkl")
    print("  - scaler.pkl")
    print("  - model_info.json")


if __name__ == '__main__':
    main()


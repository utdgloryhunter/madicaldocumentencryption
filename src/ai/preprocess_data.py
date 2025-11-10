"""
Data Preprocessing for Time-Series Medical Data

Converts 30-day patient records to aggregated features for ML training.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple


def aggregate_time_series(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate 30-day time series data to single record per patient.
    
    For each patient, creates:
    - Mean, std, min, max of each vital sign
    - Trend (slope) of critical vitals
    - Last day values
    
    Args:
        df: DataFrame with 30-day records per patient
        
    Returns:
        Aggregated DataFrame with one row per patient
    """
    features = []
    
    # Get unique patients
    for patient_id in df['patient_id'].unique():
        patient_data = df[df['patient_id'] == patient_id].sort_values('day')
        
        # Get target (same for all 30 days)
        target = patient_data['progressed_to_critical'].iloc[0]
        
        # Extract vital sign columns
        vital_cols = [
            'bp_systolic', 'bp_diastolic', 'heart_rate',
            'respiratory_rate', 'temperature', 'oxygen_saturation',
            'med_adherence', 'symptom_severity'
        ]
        
        patient_features = {'patient_id': patient_id}
        
        # For each vital sign, compute aggregations
        for col in vital_cols:
            values = patient_data[col].values
            
            # Statistical features
            patient_features[f'{col}_mean'] = np.mean(values)
            patient_features[f'{col}_std'] = np.std(values)
            patient_features[f'{col}_min'] = np.min(values)
            patient_features[f'{col}_max'] = np.max(values)
            
            # Trend (slope) using linear regression
            if len(values) > 1:
                x = np.arange(len(values))
                slope = np.polyfit(x, values, 1)[0]
                patient_features[f'{col}_trend'] = slope
            else:
                patient_features[f'{col}_trend'] = 0
            
            # Last day value (current state)
            patient_features[f'{col}_last'] = values[-1]
        
        # Additional derived features
        patient_features['bp_systolic_mean'] = patient_data['bp_systolic'].mean()
        patient_features['bp_diastolic_mean'] = patient_data['bp_diastolic'].mean()
        patient_features['mean_arterial_pressure'] = (
            patient_features['bp_systolic_mean'] + 
            2 * patient_features['bp_diastolic_mean']
        ) / 3
        
        patient_features['progressed_to_critical'] = target
        
        features.append(patient_features)
    
    return pd.DataFrame(features)


def preprocess_dataset(raw_csv_path: str, output_path: str = None) -> pd.DataFrame:
    """
    Preprocess the raw dataset for ML training.
    
    Args:
        raw_csv_path: Path to raw dataset CSV
        output_path: Optional path to save processed data
        
    Returns:
        Processed DataFrame ready for training
    """
    print("Loading raw dataset...")
    df = pd.read_csv(raw_csv_path)
    print(f"Loaded {len(df)} records for {df['patient_id'].nunique()} patients")
    
    print("\nAggregating 30-day time series...")
    aggregated = aggregate_time_series(df)
    print(f"Aggregated to {len(aggregated)} patient records")
    
    # Show class distribution
    print("\nClass distribution:")
    print(aggregated['progressed_to_critical'].value_counts())
    
    # Save processed data if path provided
    if output_path:
        aggregated.to_csv(output_path, index=False)
        print(f"\nSaved processed data to: {output_path}")
    
    return aggregated


def get_feature_columns(df: pd.DataFrame) -> list:
    """Get feature column names (excluding patient_id and target)."""
    return [col for col in df.columns 
            if col not in ['patient_id', 'progressed_to_critical']]


def main():
    """Main preprocessing pipeline."""
    # Paths
    base_dir = Path(__file__).parent.parent.parent
    raw_data = base_dir / 'data' / 'ml_training' / 'raw' / 'ehr_disease_progression.csv'
    processed_data = base_dir / 'data' / 'ml_training' / 'processed' / 'aggregated_patients.csv'
    
    # Create processed directory if needed
    processed_data.parent.mkdir(exist_ok=True)
    
    # Run preprocessing
    df = preprocess_dataset(str(raw_data), str(processed_data))
    
    print("\nFeature columns:")
    feature_cols = get_feature_columns(df)
    print(f"Total features: {len(feature_cols)}")
    
    print("\n✅ Preprocessing complete!")


if __name__ == '__main__':
    main()





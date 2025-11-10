"""
Feature Mapping for ML Model

Maps single-record vital signs to aggregated time-series features.
"""

from typing import Dict, List


# Feature order expected by trained model (49 features)
FEATURE_ORDER = [
    'bp_systolic_mean', 'bp_systolic_std', 'bp_systolic_min', 'bp_systolic_max', 
    'bp_systolic_trend', 'bp_systolic_last',
    'bp_diastolic_mean', 'bp_diastolic_std', 'bp_diastolic_min', 'bp_diastolic_max',
    'bp_diastolic_trend', 'bp_diastolic_last',
    'heart_rate_mean', 'heart_rate_std', 'heart_rate_min', 'heart_rate_max',
    'heart_rate_trend', 'heart_rate_last',
    'respiratory_rate_mean', 'respiratory_rate_std', 'respiratory_rate_min',
    'respiratory_rate_max', 'respiratory_rate_trend', 'respiratory_rate_last',
    'temperature_mean', 'temperature_std', 'temperature_min', 'temperature_max',
    'temperature_trend', 'temperature_last',
    'oxygen_saturation_mean', 'oxygen_saturation_std', 'oxygen_saturation_min',
    'oxygen_saturation_max', 'oxygen_saturation_trend', 'oxygen_saturation_last',
    'med_adherence_mean', 'med_adherence_std', 'med_adherence_min',
    'med_adherence_max', 'med_adherence_trend', 'med_adherence_last',
    'symptom_severity_mean', 'symptom_severity_std', 'symptom_severity_min',
    'symptom_severity_max', 'symptom_severity_trend', 'symptom_severity_last',
    'mean_arterial_pressure'
]


def map_single_record_to_features(patient_data: Dict[str, float]) -> List[float]:
    """
    Map single-record vital signs to aggregated feature vector.
    
    For single records, we use the observed value as both mean, min, max, and last.
    We can't compute std or trend from a single observation.
    
    Args:
        patient_data: Dictionary with vital signs from single record
        
    Returns:
        Feature vector matching training format (49 features)
    """
    feature_vector = []
    
    # Helper to get value or zero
    def get_val(key, default=0.0):
        return patient_data.get(key, default)
    
    # Map each vital to its 6 features (mean, std, min, max, trend, last)
    vitals_map = {
        'bp_systolic': get_val('systolic_bp', 0.0),
        'bp_diastolic': get_val('diastolic_bp', 0.0),
        'heart_rate': get_val('heart_rate', 0.0),
        'respiratory_rate': get_val('respiratory_rate', 0.0),
        'temperature': get_val('temperature', 98.6),
        'oxygen_saturation': get_val('oxygen_saturation', 98.0),
        'med_adherence': get_val('med_adherence', 1.0),
        'symptom_severity': get_val('symptom_severity', 1.0),
    }
    
    # Generate 6 features for each vital
    for vital_name, value in vitals_map.items():
        feature_vector.extend([
            value,   # mean
            0.0,     # std (unknown for single record)
            value,   # min
            value,   # max
            0.0,     # trend (unknown for single record)
            value,   # last
        ])
    
    # Mean arterial pressure (derived feature)
    map_val = (get_val('systolic_bp', 0) + 2 * get_val('diastolic_bp', 0)) / 3
    feature_vector.append(map_val)
    
    return feature_vector





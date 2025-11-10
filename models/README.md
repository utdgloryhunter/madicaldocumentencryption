# Trained Models

## Purpose
This directory contains pre-trained machine learning models for the hospital security system.

## Files

### `random_forest_risk_model.pkl`
- **Type:** RandomForestClassifier
- **Purpose:** Cardiovascular risk prediction
- **Features:** 8 vital signs aggregated from 30-day time series
- **Output:** Binary classification (critical vs non-critical)

### `scaler.pkl`
- **Type:** StandardScaler
- **Purpose:** Feature normalization for ML model

### `model_info.json`
- **Type:** JSON metadata
- **Purpose:** Model version, training date, accuracy metrics

## Training
Models are trained using `src/ai/model_trainer.py` and saved automatically.

## Usage
Models are loaded automatically by `src/ai/encrypted_ml.py` when the system initializes.





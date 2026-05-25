"""
Hospital-Acquired Infections (HAI) Dataset Generator
Generates synthetic realistic data for HAI prediction system
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_hai_dataset(n_samples=2000, save_path='data/hai_data.csv'):
    """
    Generate synthetic HAI patient dataset with realistic patterns
    """
    np.random.seed(42)
    
    # Time-based features
    admission_dates = [datetime(2023, 1, 1) + timedelta(days=x) for x in range(n_samples)]
    
    # Patient demographics
    ages = np.random.normal(65, 20, n_samples).clip(18, 100).astype(int)
    genders = np.random.choice(['M', 'F'], n_samples)
    
    # Clinical indicators
    comorbidities = np.random.choice(['None', 'Diabetes', 'Heart Disease', 'COPD', 'Renal Disease', 'Multiple'], n_samples)
    diabetes = (comorbidities == 'Diabetes') | (comorbidities == 'Multiple')
    heart_disease = (comorbidities == 'Heart Disease') | (comorbidities == 'Multiple')
    
    # Hospital stay characteristics
    los_days = np.random.exponential(8, n_samples).astype(int) + 1
    icu_admission = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    ventilator_use = np.random.choice([0, 1], n_samples, p=[0.8, 0.2])
    catheter_use = np.random.choice([0, 1], n_samples, p=[0.75, 0.25])
    
    # Antibiotic use
    antibiotic_days = np.where(np.random.random(n_samples) < 0.6, np.random.exponential(5, n_samples).astype(int), 0)
    prophylactic_antibiotics = np.random.choice([0, 1], n_samples, p=[0.65, 0.35])
    
    # Lab values (normalized)
    wbc_count = np.random.normal(7.5, 4, n_samples).clip(1, 30)  # White blood cells
    creatinine = np.random.normal(1.0, 0.8, n_samples).clip(0.5, 5)  # Kidney function
    bmi = np.random.normal(27, 6, n_samples).clip(15, 60)
    temperature_avg = np.random.normal(37.2, 0.8, n_samples)
    
    # Infection indicators
    prior_infections = np.random.choice([0, 1], n_samples, p=[0.85, 0.15])
    hygiene_score = np.random.exponential(0.6, n_samples).clip(0, 1)
    
    # Infection status (target variable) - with realistic correlation
    hai = np.zeros(n_samples)
    for i in range(n_samples):
        risk_score = (
            0.2 * icu_admission[i] +
            0.15 * ventilator_use[i] +
            0.15 * catheter_use[i] +
            0.1 * (antibiotic_days[i] > 5) +
            0.1 * diabetes[i] +
            0.1 * (ages[i] > 70) +
            0.1 * (los_days[i] > 10) +
            0.05 * prior_infections[i] +
            -(0.1 * hygiene_score[i])
        )
        
        hai[i] = 1 if risk_score > 0.4 else 0
    hai = hai.astype(int)
    
    # Create DataFrame
    df = pd.DataFrame({
        'patient_id': range(1, n_samples + 1),
        'age': ages,
        'gender': genders,
        'admission_date': admission_dates,
        'los_days': los_days,
        'icu_admission': icu_admission,
        'ventilator_use': ventilator_use,
        'catheter_use': catheter_use,
        'antibiotic_days': antibiotic_days,
        'prophylactic_antibiotics': prophylactic_antibiotics,
        'wbc_count': wbc_count,
        'creatinine': creatinine,
        'bmi': bmi,
        'temperature_avg': temperature_avg,
        'prior_infections': prior_infections,
        'hygiene_score': hygiene_score,
        'diabetes': diabetes.astype(int),
        'heart_disease': heart_disease.astype(int),
        'comorbidities': comorbidities,
        'hai': hai
    })
    
    # Save dataset
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False)
    print(f"✓ Dataset generated: {save_path}")
    print(f"  Shape: {df.shape}")
    print(f"  HAI cases: {hai.sum()} ({100*hai.sum()/len(hai):.1f}%)")
    
    return df

if __name__ == "__main__":
    generate_hai_dataset()

"""
HAI Early Warning System - Main Training and Setup Script
Orchestrates dataset generation, model training, and system initialization
"""

import sys
import os
import pandas as pd
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from data.dataset_generator import generate_hai_dataset
from models.hai_models import HAIPredictionModel

def main():
    print("\n" + "="*70)
    print("AI-BASED EARLY WARNING SYSTEM FOR HOSPITAL-ACQUIRED INFECTIONS")
    print("="*70)
    
    # Step 1: Generate Dataset
    print("\n" + "-"*70)
    print("STEP 1: GENERATING SYNTHETIC DATASET")
    print("-"*70)
    
    data_path = os.path.join(project_root, 'data', 'hai_data.csv')
    try:
        df = generate_hai_dataset(n_samples=2000, save_path=data_path)
        print(f"\n✓ Dataset Statistics:")
        print(f"  - Total Records: {len(df)}")
        print(f"  - HAI Cases: {df['hai'].sum()} ({100*df['hai'].sum()/len(df):.1f}%)")
        print(f"  - Healthy Cases: {(df['hai']==0).sum()} ({100*(df['hai']==0).sum()/len(df):.1f}%)")
        print(f"  - Features: {len(df.columns) - 1}")
    except Exception as e:
        print(f"✗ Error generating dataset: {e}")
        return False
    
    # Step 2: Train Models
    print("\n" + "-"*70)
    print("STEP 2: TRAINING MACHINE LEARNING MODELS")
    print("-"*70)
    
    try:
        model_system = HAIPredictionModel(model_dir=os.path.join(project_root, 'models'))
        results = model_system.train(df)
        
        print("\n✓ Model Training Summary:")
        for model_name, metrics in results.items():
            print(f"\n  {model_name}:")
            for metric, value in metrics.items():
                print(f"    - {metric.capitalize()}: {value:.4f}")
    
    except Exception as e:
        print(f"✗ Error training models: {e}")
        return False
    
    # Step 3: Test Predictions
    print("\n" + "-"*70)
    print("STEP 3: TESTING PREDICTIONS")
    print("-"*70)
    
    try:
        # Test with a sample patient
        test_patient = {
            'age': 65,
            'gender': 'M',
            'los_days': 10,
            'icu_admission': 1,
            'ventilator_use': 1,
            'catheter_use': 1,
            'antibiotic_days': 7,
            'prophylactic_antibiotics': 1,
            'wbc_count': 11.0,
            'creatinine': 1.5,
            'bmi': 28,
            'temperature_avg': 37.8,
            'prior_infections': 1,
            'hygiene_score': 0.6,
            'diabetes': 1,
            'heart_disease': 0,
            'comorbidities': 'Diabetes'
        }
        
        prediction = model_system.predict(test_patient, 'Gradient Boosting')
        print(f"\n✓ Test Prediction Result:")
        print(f"  - Risk Score: {prediction['risk_score']:.4f}")
        print(f"  - Prediction: {'HAI Likely' if prediction['prediction'] == 1 else 'No HAI'}")
        print(f"  - Confidence: {prediction['confidence']:.4f}")
    
    except Exception as e:
        print(f"✗ Error testing predictions: {e}")
        return False
    
    # Step 4: System Ready
    print("\n" + "-"*70)
    print("STEP 4: SYSTEM STATUS")
    print("-"*70)
    
    print("\n✓ HAI Early Warning System Ready!")
    print("\n  Project Structure:")
    print(f"  ├── data/hai_data.csv")
    print(f"  ├── models/*.pkl (trained models)")
    print(f"  ├── backend/app.py")
    print(f"  └── frontend/index.html")
    
    print("\n  Next Steps:")
    print("  1. Install dependencies: pip install -r requirements.txt")
    print("  2. Run the backend: python backend/app.py")
    print("  3. Open browser: http://127.0.0.1:5000")
    
    print("\n" + "="*70)
    print("✓ SETUP COMPLETE")
    print("="*70 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

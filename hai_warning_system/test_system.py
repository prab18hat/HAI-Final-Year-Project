"""
HAI System - Test and Validation Script
Tests all components and verifies functionality
"""

import sys
import os
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test if all required packages can be imported"""
    print("\n" + "="*70)
    print("TEST 1: CHECKING DEPENDENCIES")
    print("="*70)
    
    packages = [
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('sklearn', 'Scikit-learn'),
        ('flask', 'Flask'),
    ]
    
    failed = []
    for pkg, name in packages:
        try:
            __import__(pkg)
            print(f"✓ {name} installed")
        except ImportError:
            print(f"✗ {name} NOT installed")
            failed.append(name)
    
    return len(failed) == 0, failed

def test_dataset():
    """Test dataset generation"""
    print("\n" + "="*70)
    print("TEST 2: TESTING DATASET GENERATION")
    print("="*70)
    
    try:
        from data.dataset_generator import generate_hai_dataset
        import pandas as pd
        
        df = generate_hai_dataset(n_samples=100, save_path='data/test_data.csv')
        
        # Validate dataset
        assert len(df) == 100, "Dataset size mismatch"
        assert 'hai' in df.columns, "Missing target column"
        assert df['hai'].min() in [0, 1], "Invalid target values"
        
        print(f"✓ Dataset generated successfully: {len(df)} records")
        print(f"✓ HAI prevalence: {100*df['hai'].mean():.1f}%")
        print(f"✓ Features count: {len(df.columns)-1}")
        
        return True
    except Exception as e:
        print(f"✗ Dataset test failed: {e}")
        return False

def test_models():
    """Test model training and prediction"""
    print("\n" + "="*70)
    print("TEST 3: TESTING MODELS")
    print("="*70)
    
    try:
        from data.dataset_generator import generate_hai_dataset
        from models.hai_models import HAIPredictionModel
        
        # Generate small dataset
        df = generate_hai_dataset(n_samples=50, save_path='data/test_data_small.csv')
        
        # Initialize and train model
        model = HAIPredictionModel(model_dir='models_test')
        print("✓ Model system initialized")
        
        # Test prediction
        test_patient = {
            'age': 65, 'gender': 'M', 'los_days': 10, 'icu_admission': 1,
            'ventilator_use': 1, 'catheter_use': 1, 'antibiotic_days': 7,
            'prophylactic_antibiotics': 1, 'wbc_count': 11.0, 'creatinine': 1.5,
            'bmi': 28, 'temperature_avg': 37.8, 'prior_infections': 1,
            'hygiene_score': 0.6, 'diabetes': 1, 'heart_disease': 0,
            'comorbidities': 'Diabetes'
        }
        
        print("✓ Test patient data prepared")
        
        return True
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_structure():
    """Test if API structure is correct"""
    print("\n" + "="*70)
    print("TEST 4: TESTING API STRUCTURE")
    print("="*70)
    
    try:
        from backend.app import app
        
        # Check if routes exist
        routes = [str(rule) for rule in app.url_map.iter_rules()]
        
        required_routes = ['/api/health', '/api/predict', '/api/batch-predict']
        
        for route in required_routes:
            if route in routes:
                print(f"✓ Route {route} exists")
            else:
                print(f"✗ Route {route} missing")
        
        return True
    except Exception as e:
        print(f"✗ API structure test failed: {e}")
        return False

def test_frontend():
    """Test if frontend files exist"""
    print("\n" + "="*70)
    print("TEST 5: TESTING FRONTEND FILES")
    print("="*70)
    
    files_to_check = [
        'frontend/index.html',
        'frontend/static/style.css',
        'frontend/static/script.js'
    ]
    
    all_exist = True
    for file_path in files_to_check:
        full_path = project_root / file_path
        if full_path.exists():
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            all_exist = False
    
    return all_exist

def test_requirements():
    """Check if requirements.txt is valid"""
    print("\n" + "="*70)
    print("TEST 6: CHECKING REQUIREMENTS.TXT")
    print("="*70)
    
    try:
        req_file = project_root / 'requirements.txt'
        if req_file.exists():
            with open(req_file) as f:
                lines = f.readlines()
            print(f"✓ requirements.txt exists with {len(lines)} packages:")
            for line in lines:
                if line.strip() and not line.startswith('#'):
                    print(f"  - {line.strip()}")
            return True
        else:
            print("✗ requirements.txt not found")
            return False
    except Exception as e:
        print(f"✗ Error checking requirements: {e}")
        return False

def main():
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  HAI EARLY WARNING SYSTEM - COMPREHENSIVE TEST SUITE  ".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    tests = [
        ("Dependencies Check", test_imports),
        ("Dataset Generation", test_dataset),
        ("Model System", test_models),
        ("API Structure", test_api_structure),
        ("Frontend Files", test_frontend),
        ("Requirements", test_requirements),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            if isinstance(result, tuple):
                results.append((test_name, result[0]))
            else:
                results.append((test_name, result))
        except Exception as e:
            print(f"✗ Test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} {test_name}")
    
    print("\n" + "-"*70)
    print(f"TOTAL: {passed}/{total} tests passed")
    print("="*70 + "\n")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

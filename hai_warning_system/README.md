# AI-Based Early Warning System for Hospital-Acquired Infections (HAI)

## Project Overview

This is a comprehensive machine learning system that predicts the risk of Hospital-Acquired Infections (HAI) in hospitalized patients. The system uses multiple ML algorithms to provide early warning and risk assessment for healthcare professionals.

### Key Features

- **Multiple ML Models**: Logistic Regression, Random Forest, and Gradient Boosting classifiers
- **Real-time Predictions**: Individual patient risk assessment
- **Batch Analysis**: Process multiple patients simultaneously
- **Web Interface**: Interactive frontend for easy access
- **REST API**: Complete backend API for integration
- **Synthetic Dataset**: Realistic HAI patient data generation

## Project Structure

```
hai_warning_system/
├── data/
│   ├── dataset_generator.py       # Dataset generation script
│   └── hai_data.csv               # Generated dataset
├── models/
│   ├── hai_models.py              # ML model classes
│   ├── *.pkl                      # Trained model files
│   ├── scaler.pkl                 # Feature scaler
│   ├── encoders.pkl               # Categorical encoders
│   └── feature_names.pkl          # Feature names
├── backend/
│   └── app.py                     # Flask API server
├── frontend/
│   ├── index.html                 # Web interface
│   └── static/
│       ├── style.css              # Styling
│       └── script.js              # Frontend logic
├── requirements.txt               # Python dependencies
├── train_and_setup.py            # Setup script
└── README.md                      # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
cd hai_warning_system
pip install -r requirements.txt
```

### Step 2: Generate Dataset and Train Models

```bash
python train_and_setup.py
```

This will:
- Generate 2000 synthetic patient records
- Train 3 ML models
- Validate model performance
- Save trained models

### Step 3: Start the Backend Server

```bash
python backend/app.py
```

The API will be available at `http://127.0.0.1:5000`

### Step 4: Access the Web Interface

Open your browser and navigate to:
```
http://127.0.0.1:5000
```

## How to Use

### Single Patient Prediction

1. Go to "Single Patient" tab
2. Fill in patient information:
   - Demographics (age, gender)
   - Hospital stay details (ICU, duration)
   - Medical equipment usage
   - Lab values and vital signs
   - Comorbidities
3. Click "Predict Risk"
4. View prediction results with risk level and recommendations

### Batch Analysis

1. Go to "Batch Analysis" tab
2. Either:
   - Click "Generate Sample Data" to create test patients
   - Paste your own JSON data
3. Click "Analyze Batch"
4. Review results in the table

### Dashboard

View system status, loaded models, and feature information.

## API Endpoints

### Health Check
```
GET /api/health
```
Returns system status and model availability.

### Single Prediction
```
POST /api/predict
Content-Type: application/json

{
  "age": 65,
  "gender": "M",
  "los_days": 10,
  "icu_admission": 1,
  "ventilator_use": 1,
  "catheter_use": 1,
  "antibiotic_days": 7,
  "prophylactic_antibiotics": 1,
  "wbc_count": 11.0,
  "creatinine": 1.5,
  "bmi": 28,
  "temperature_avg": 37.8,
  "prior_infections": 1,
  "hygiene_score": 0.6,
  "diabetes": 1,
  "heart_disease": 0,
  "comorbidities": "Diabetes"
}
```

Response:
```json
{
  "prediction": 1,
  "risk_score": 0.752,
  "confidence": 0.842,
  "risk_level": "HIGH",
  "recommendation": "Urgent intervention required...",
  "model": "Gradient Boosting",
  "timestamp": "2024-03-30T10:30:00"
}
```

### Batch Prediction
```
POST /api/batch-predict
```

### Patient Analysis (All Models)
```
POST /api/patient-analysis
```

## Model Performance

The trained models achieve the following performance metrics:

- **Accuracy**: Individual model predictions
- **Precision**: Low false positive rate
- **Recall**: Catches most HAI cases
- **F1 Score**: Balanced performance
- **ROC-AUC**: Excellent discrimination ability

## Risk Classification

- **LOW** (< 30%): Continue routine monitoring
- **MEDIUM** (30-60%): Increase monitoring, review protocols
- **HIGH** (> 60%): Urgent intervention needed

## Features Used for Prediction

1. **Demographics**: Age, Gender
2. **Hospital Stay**: Length of stay, ICU admission
3. **Equipment**: Ventilator use, Catheter use
4. **Treatment**: Antibiotic days, Prophylactic antibiotics
5. **Lab Values**: WBC count, Creatinine
6. **Vital Signs**: BMI, Temperature
7. **Medical History**: Prior infections, Comorbidities, Diabetes, Heart disease
8. **Infection Control**: Hygiene score

## Dataset Details

The system uses a synthetic dataset with:
- **2000 patient records**
- **19 features** per patient
- **Realistic HAI prevalence** (~15-20%)
- **Correlated risk factors** for medical accuracy

## Technologies Used

- **Python 3**: Core programming language
- **Flask**: Web framework for API
- **scikit-learn**: Machine learning models
- **pandas/numpy**: Data processing
- **HTML/CSS/JavaScript**: Frontend interface

## Testing

Run the test suite:
```bash
python test_system.py
```

## Performance Considerations

- Models trained on 2000 records with stratified cross-validation
- Feature scaling applied for better model performance
- Categorical encoding for non-numeric features
- Ensemble methods for robust predictions

## Deployment

For production deployment:

1. **Development Server** (current):
   ```bash
   python backend/app.py
   ```

2. **Production Server** (with Gunicorn):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
   ```

3. **Docker Deployment** (optional):
   - Create Dockerfile for containerization
   - Use Docker Compose for orchestration

## Future Enhancements

- Real-time patient data integration
- Hospital DBMS integration
- Advanced visualization dashboards
- Mobile application
- 24/7 monitoring capabilities
- Alert notification system
- Historical trend analysis

## Credits

Final Year Project - AI-Based Early Warning System for HAI
Healthcare AI Application - 2024

## License

MIT License - Open for educational and research purposes

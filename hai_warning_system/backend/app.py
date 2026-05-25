"""
Flask Backend API for HAI Warning System
Main application server
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from models.hai_models import HAIPredictionModel

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend/static')
CORS(app)

# Initialize model
model = HAIPredictionModel(model_dir=os.path.join(os.path.dirname(__file__), '..', 'models'))
model_loaded = False

def load_models():
    """Load trained models"""
    global model_loaded
    try:
        model.load_model('Gradient Boosting')
        model_loaded = True
        print("✓ Models loaded successfully")
    except Exception as e:
        print(f"✗ Error loading models: {e}")
        model_loaded = False

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models_loaded': model_loaded
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict HAI risk for a patient"""
    if not model_loaded:
        return jsonify({'error': 'Models not loaded'}), 500
    
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = [
            'age', 'gender', 'los_days', 'icu_admission', 
            'ventilator_use', 'catheter_use', 'antibiotic_days',
            'wbc_count', 'creatinine', 'bmi', 'temperature_avg'
        ]
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # Make prediction
        result = model.predict(data, model_name='Gradient Boosting')
        
        # Add risk level classification
        risk_score = result['risk_score']
        if risk_score < 0.3:
            result['risk_level'] = 'LOW'
            result['recommendation'] = 'Continue routine monitoring'
        elif risk_score < 0.6:
            result['risk_level'] = 'MEDIUM'
            result['recommendation'] = 'Increase monitoring frequency, review infection control measures'
        else:
            result['risk_level'] = 'HIGH'
            result['recommendation'] = 'Urgent intervention required, escalate to infection control team'
        
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """Batch prediction for multiple patients"""
    if not model_loaded:
        return jsonify({'error': 'Models not loaded'}), 500
    
    try:
        data = request.get_json()
        patients = data.get('patients', [])
        
        results = []
        for patient_data in patients:
            try:
                result = model.predict(patient_data, model_name='Gradient Boosting')
                
                # Classify risk
                risk_score = result['risk_score']
                if risk_score < 0.3:
                    result['risk_level'] = 'LOW'
                elif risk_score < 0.6:
                    result['risk_level'] = 'MEDIUM'
                else:
                    result['risk_level'] = 'HIGH'
                
                results.append(result)
            except Exception as e:
                results.append({'error': str(e)})
        
        return jsonify({'results': results, 'total': len(results)})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/patient-analysis', methods=['POST'])
def patient_analysis():
    """Detailed analysis for a patient"""
    if not model_loaded:
        return jsonify({'error': 'Models not loaded'}), 500
    
    try:
        data = request.get_json()
        
        # Get predictions from all models
        results = {}
        for model_name in ['Logistic Regression', 'Random Forest', 'Gradient Boosting']:
            try:
                predictions = model.predict(data, model_name=model_name)
                results[model_name] = predictions
            except:
                results[model_name] = {'error': 'Model not available'}
        
        # Calculate ensemble prediction
        probs = [r.get('risk_score', 0.5) for r in results.values() if 'risk_score' in r]
        ensemble_score = sum(probs) / len(probs) if probs else 0.5
        
        return jsonify({
            'individual_models': results,
            'ensemble_prediction': {
                'risk_score': float(ensemble_score),
                'risk_level': 'HIGH' if ensemble_score > 0.6 else 'MEDIUM' if ensemble_score > 0.3 else 'LOW'
            },
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get information about loaded models"""
    return jsonify({
        'models_loaded': model_loaded,
        'available_models': list(model.models.keys()),
        'features_used': model.feature_names if hasattr(model, 'feature_names') else None,
        'timestamp': datetime.now().isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("="*60)
    print("HAI WARNING SYSTEM - BACKEND API")
    print("="*60)
    
    # Load models on startup
    load_models()
    
    # Start server - bind to 0.0.0.0 for hosting, use PORT env var
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=port)

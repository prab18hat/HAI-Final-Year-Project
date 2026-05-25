"""
Machine Learning Models for HAI Prediction
Trains and manages predictive models
"""

import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve
)
import warnings
warnings.filterwarnings('ignore')

class HAIPredictionModel:
    def __init__(self, model_dir='models'):
        self.model_dir = model_dir
        self.models = {}
        self.scaler = None
        self.encoders = {}
        self.feature_names = None
        os.makedirs(model_dir, exist_ok=True)
    
    def prepare_data(self, df):
        """Prepare and preprocess data"""
        df = df.copy()
        
        # Encode categorical variables
        le_gender = LabelEncoder()
        df['gender'] = le_gender.fit_transform(df['gender'])
        self.encoders['gender'] = le_gender
        
        le_comorbidities = LabelEncoder()
        df['comorbidities'] = le_comorbidities.fit_transform(df['comorbidities'])
        self.encoders['comorbidities'] = le_comorbidities
        
        # Drop non-predictive columns
        drop_cols = ['patient_id', 'admission_date']
        X = df.drop(['hai'] + drop_cols, axis=1)
        y = df['hai']
        
        self.feature_names = X.columns.tolist()
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        X = pd.DataFrame(X_scaled, columns=self.feature_names)
        
        return X, y
    
    def train(self, df):
        """Train multiple models"""
        print("\n" + "="*60)
        print("TRAINING HAI PREDICTION MODELS")
        print("="*60)
        
        X, y = self.prepare_data(df)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        models_to_train = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42)
        }
        
        results = {}
        
        for name, model in models_to_train.items():
            print(f"\n>>> Training {name}...")
            
            # Train model
            model.fit(X_train, y_train)
            self.models[name] = model
            
            # Evaluate
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]
            
            metrics = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred),
                'recall': recall_score(y_test, y_pred),
                'f1': f1_score(y_test, y_pred),
                'roc_auc': roc_auc_score(y_test, y_pred_proba)
            }
            
            results[name] = metrics
            
            print(f"  ✓ Accuracy:  {metrics['accuracy']:.4f}")
            print(f"  ✓ Precision: {metrics['precision']:.4f}")
            print(f"  ✓ Recall:    {metrics['recall']:.4f}")
            print(f"  ✓ F1 Score:  {metrics['f1']:.4f}")
            print(f"  ✓ ROC-AUC:   {metrics['roc_auc']:.4f}")
            
            # Save model
            model_path = os.path.join(self.model_dir, f'{name.replace(" ", "_")}.pkl')
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            print(f"  ✓ Saved to: {model_path}")
        
        # Save preprocessors
        with open(os.path.join(self.model_dir, 'scaler.pkl'), 'wb') as f:
            pickle.dump(self.scaler, f)
        with open(os.path.join(self.model_dir, 'encoders.pkl'), 'wb') as f:
            pickle.dump(self.encoders, f)
        with open(os.path.join(self.model_dir, 'feature_names.pkl'), 'wb') as f:
            pickle.dump(self.feature_names, f)
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE ✓")
        print("="*60)
        
        return results
    
    def predict(self, patient_data, model_name='Gradient Boosting'):
        """Make prediction for a patient"""
        if model_name not in self.models:
            self.load_model(model_name)
        
        # Prepare input
        X = self._prepare_input(patient_data)
        
        model = self.models[model_name]
        prediction = model.predict(X)[0]
        probability = model.predict_proba(X)[0]
        
        return {
            'prediction': int(prediction),
            'risk_score': float(probability[1]),
            'confidence': float(max(probability)),
            'model': model_name
        }
    
    def _prepare_input(self, patient_data):
        """Prepare single patient input for prediction"""
        # Create DataFrame with same structure as training
        input_df = pd.DataFrame([patient_data])
        
        # Encode categorical variables
        if 'gender' in input_df.columns:
            input_df['gender'] = self.encoders['gender'].transform(input_df['gender'])
        if 'comorbidities' in input_df.columns:
            input_df['comorbidities'] = self.encoders['comorbidities'].transform(input_df['comorbidities'])
        
        # Select only training features
        input_df = input_df[self.feature_names]
        
        # Scale
        X_scaled = self.scaler.transform(input_df)
        
        return X_scaled
    
    def load_model(self, model_name='Gradient Boosting'):
        """Load trained model from disk"""
        with open(os.path.join(self.model_dir, f'{model_name.replace(" ", "_")}.pkl'), 'rb') as f:
            self.models[model_name] = pickle.load(f)
        
        with open(os.path.join(self.model_dir, 'scaler.pkl'), 'rb') as f:
            self.scaler = pickle.load(f)
        
        with open(os.path.join(self.model_dir, 'encoders.pkl'), 'rb') as f:
            self.encoders = pickle.load(f)
        
        with open(os.path.join(self.model_dir, 'feature_names.pkl'), 'rb') as f:
            self.feature_names = pickle.load(f)

if __name__ == "__main__":
    print("HAI Prediction Model System Loaded")

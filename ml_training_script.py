"""
ML Training Script for VIT Enterprise Security Solution
Trains custom models for Indian PII detection
"""

import json
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import pickle
from typing import Dict, List, Tuple
import re

class PIIMLTrainer:
    def __init__(self):
        """Initialize ML trainer for PII detection"""
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 3),
            stop_words='english'
        )
        self.classifier = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=20
        )
        
        # Indian PII patterns for training data generation
        self.indian_pii_patterns = {
            'aadhaar': [
                r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
                r'\b\d{12}\b'
            ],
            'pan': [
                r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'
            ],
            'phone': [
                r'\b\+?91[-.\s]?\d{10}\b',
                r'\b\d{10}\b'
            ],
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            ],
            'name': [
                r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'
            ]
        }
    
    def generate_training_data(self, num_samples: int = 1000) -> Tuple[List[str], List[str]]:
        """Generate synthetic training data for Indian PII"""
        texts = []
        labels = []
        
        # Sample Indian names
        indian_names = [
            "Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sneha Singh",
            "Vikram Gupta", "Anita Reddy", "Suresh Kumar", "Meera Joshi",
            "Ravi Verma", "Kavita Agarwal", "Deepak Sharma", "Sunita Patel"
        ]
        
        # Sample Indian companies
        indian_companies = [
            "Tech Solutions Pvt Ltd", "Infosys Technologies", "TCS Limited",
            "Wipro Technologies", "HCL Technologies", "Mahindra Group",
            "Reliance Industries", "Tata Consultancy Services"
        ]
        
        # Sample contexts
        contexts = [
            "Employee verification form for {}",
            "Personal details of {} include",
            "Contact information for {} is",
            "Identity verification for {} shows",
            "Documentation for {} contains"
        ]
        
        for i in range(num_samples):
            # Generate random PII data
            name = np.random.choice(indian_names)
            company = np.random.choice(indian_companies)
            context = np.random.choice(contexts)
            
            # Generate Aadhaar
            aadhaar = f"{np.random.randint(1000, 9999)} {np.random.randint(1000, 9999)} {np.random.randint(1000, 9999)}"
            
            # Generate PAN
            pan = f"{''.join(np.random.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 5))}{np.random.randint(1000, 9999)}{np.random.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 1)[0]}"
            
            # Generate phone
            phone = f"+91-{np.random.randint(1000000000, 9999999999)}"
            
            # Generate email
            email = f"{name.lower().replace(' ', '.')}@company.com"
            
            # Create text with PII
            text = f"""
            {context.format(name)}
            Name: {name}
            Aadhaar Number: {aadhaar}
            PAN Number: {pan}
            Phone: {phone}
            Email: {email}
            Company: {company}
            """
            
            texts.append(text.strip())
            
            # Create labels (1 if contains PII, 0 if not)
            labels.append(1)  # All our generated texts contain PII
        
        # Generate some non-PII texts
        non_pii_texts = [
            "This is a general document about company policies.",
            "The meeting will be held at 3 PM tomorrow.",
            "Please review the attached presentation.",
            "The project deadline has been extended.",
            "All employees must attend the training session."
        ]
        
        for text in non_pii_texts * (num_samples // 10):
            texts.append(text)
            labels.append(0)
        
        return texts, labels
    
    def train_model(self, texts: List[str], labels: List[str]) -> Dict:
        """Train the ML model"""
        print("🔄 Training ML model...")
        
        # Vectorize texts
        X = self.vectorizer.fit_transform(texts)
        y = np.array(labels)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train classifier
        self.classifier.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.classifier.predict(X_test)
        
        # Calculate metrics
        accuracy = self.classifier.score(X_test, y_test)
        
        # Feature importance
        feature_names = self.vectorizer.get_feature_names_out()
        feature_importance = self.classifier.feature_importances_
        
        # Get top features
        top_features = sorted(
            zip(feature_names, feature_importance),
            key=lambda x: x[1],
            reverse=True
        )[:20]
        
        results = {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'top_features': top_features
        }
        
        print(f"✅ Model trained with accuracy: {accuracy:.3f}")
        
        return results
    
    def save_model(self, filepath: str = "pii_ml_model.pkl"):
        """Save trained model"""
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"✅ Model saved to {filepath}")
    
    def load_model(self, filepath: str = "pii_ml_model.pkl"):
        """Load trained model"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            
            print(f"✅ Model loaded from {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def predict_pii(self, text: str) -> Tuple[bool, float]:
        """Predict if text contains PII"""
        if not hasattr(self, 'vectorizer') or not hasattr(self, 'classifier'):
            raise ValueError("Model not trained or loaded")
        
        # Vectorize text
        X = self.vectorizer.transform([text])
        
        # Predict
        prediction = self.classifier.predict(X)[0]
        probability = self.classifier.predict_proba(X)[0][1]
        
        return bool(prediction), float(probability)
    
    def create_advanced_features(self, text: str) -> Dict:
        """Create advanced features for PII detection"""
        features = {}
        
        # Text length
        features['text_length'] = len(text)
        
        # Word count
        features['word_count'] = len(text.split())
        
        # Digit count
        features['digit_count'] = len(re.findall(r'\d', text))
        
        # Special character count
        features['special_char_count'] = len(re.findall(r'[!@#$%^&*(),.?":{}|<>]', text))
        
        # Email pattern
        features['has_email'] = bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text))
        
        # Phone pattern
        features['has_phone'] = bool(re.search(r'\b\+?91[-.\s]?\d{10}\b', text))
        
        # Aadhaar pattern
        features['has_aadhaar'] = bool(re.search(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', text))
        
        # PAN pattern
        features['has_pan'] = bool(re.search(r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b', text))
        
        # Name pattern
        features['has_name'] = bool(re.search(r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b', text))
        
        return features

def main():
    """Main training script"""
    print("🚀 Starting ML Training for VIT PII Detection")
    
    # Initialize trainer
    trainer = PIIMLTrainer()
    
    # Generate training data
    print("📊 Generating training data...")
    texts, labels = trainer.generate_training_data(1000)
    print(f"✅ Generated {len(texts)} training samples")
    
    # Train model
    results = trainer.train_model(texts, labels)
    
    # Print results
    print("\n📈 Training Results:")
    print(f"Accuracy: {results['accuracy']:.3f}")
    print("\nClassification Report:")
    print(results['classification_report'])
    
    print("\n🔍 Top Features:")
    for feature, importance in results['top_features'][:10]:
        print(f"{feature}: {importance:.3f}")
    
    # Save model
    trainer.save_model()
    
    # Test prediction
    print("\n🧪 Testing predictions...")
    test_texts = [
        "Name: Rajesh Kumar, Aadhaar: 1234 5678 9012, Phone: +91-9876543210",
        "This is a general document about company policies.",
        "Employee: Priya Sharma, PAN: ABCDE1234F, Email: priya@company.com"
    ]
    
    for text in test_texts:
        has_pii, confidence = trainer.predict_pii(text)
        print(f"Text: {text[:50]}...")
        print(f"Contains PII: {has_pii}, Confidence: {confidence:.3f}")
        print()

if __name__ == "__main__":
    main()

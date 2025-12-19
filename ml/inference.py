"""
ML Inference Module for Fake News Detection.
Loads trained model and provides predictions.
"""

import os
from pathlib import Path
from typing import Tuple, List, Optional
import joblib
import numpy as np

from config.settings import MLConfig
from ml.preprocessor import get_preprocessor


class FakeNewsClassifier:
    """
    Fake news classifier using trained Logistic Regression model.
    
    Provides:
    - Binary predictions (Fake/Real)
    - Probability scores
    - Feature importance for explainability
    """
    
    def __init__(self):
        """Initialize the classifier by loading model and vectorizer."""
        self.model = None
        self.vectorizer = None
        self.preprocessor = None
        self._loaded = False
        self._feature_names = None
    
    def load(self) -> bool:
        """
        Load the trained model and vectorizer.
        
        Returns:
            True if loaded successfully, False otherwise
        """
        model_path = MLConfig.MODEL_PATH
        vectorizer_path = MLConfig.VECTORIZER_PATH
        
        if not model_path.exists():
            print(f"⚠️  Model not found at {model_path}")
            print("   Run: python -m ml.trainer")
            return False
        
        if not vectorizer_path.exists():
            print(f"⚠️  Vectorizer not found at {vectorizer_path}")
            return False
        
        try:
            self.model = joblib.load(model_path)
            self.vectorizer = joblib.load(vectorizer_path)
            self.preprocessor = get_preprocessor()
            self._feature_names = self.vectorizer.get_feature_names_out()
            self._loaded = True
            print("✅ Model loaded successfully")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
            return False
    
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._loaded
    
    def predict(self, text: str) -> dict:
        """
        Predict whether text is fake or real news.
        
        Args:
            text: Raw input text
            
        Returns:
            Dictionary with prediction results
        """
        if not self._loaded:
            if not self.load():
                return {
                    "error": "Model not loaded",
                    "verdict": None,
                    "confidence": 0.0
                }
        
        # Preprocess
        processed = self.preprocessor.preprocess(text)
        
        if not processed.strip():
            return {
                "error": "Text preprocessing resulted in empty string",
                "verdict": None,
                "confidence": 0.0
            }
        
        # Vectorize
        features = self.vectorizer.transform([processed])
        
        # Predict
        prediction = self.model.predict(features)[0]
        probabilities = self.model.predict_proba(features)[0]
        
        # Get confidence (probability of predicted class)
        confidence = float(max(probabilities))
        
        # Label mapping: 0 = Fake, 1 = Real
        verdict = "REAL" if prediction == 1 else "FAKE"
        
        return {
            "verdict": verdict,
            "confidence": confidence,
            "fake_probability": float(probabilities[0]),
            "real_probability": float(probabilities[1]),
            "processed_text_length": len(processed.split())
        }
    
    def get_top_features(self, text: str, top_n: int = 10) -> List[dict]:
        """
        Get top contributing features for explainability.
        
        Args:
            text: Raw input text
            top_n: Number of top features to return
            
        Returns:
            List of feature dictionaries with 'word', 'weight', and 'direction'
        """
        if not self._loaded:
            return []
        
        # Preprocess and vectorize
        processed = self.preprocessor.preprocess(text)
        features = self.vectorizer.transform([processed])
        
        # Get non-zero feature indices
        feature_indices = features.nonzero()[1]
        
        if len(feature_indices) == 0:
            return []
        
        # Get coefficients for this text
        # For Logistic Regression, positive = Real, negative = Fake
        coefficients = self.model.coef_[0]
        
        # Calculate contribution (TF-IDF * coefficient)
        feature_contributions = []
        for idx in feature_indices:
            tfidf_value = features[0, idx]
            coef = coefficients[idx]
            contribution = tfidf_value * coef
            
            feature_contributions.append({
                "word": self._feature_names[idx],
                "tfidf": float(tfidf_value),
                "coefficient": float(coef),
                "contribution": float(contribution),
                "direction": "towards_real" if coef > 0 else "towards_fake"
            })
        
        # Sort by absolute contribution
        feature_contributions.sort(key=lambda x: abs(x["contribution"]), reverse=True)
        
        return feature_contributions[:top_n]


# Singleton instance
_classifier: Optional[FakeNewsClassifier] = None


def get_classifier() -> FakeNewsClassifier:
    """Get or create the singleton classifier instance."""
    global _classifier
    if _classifier is None:
        _classifier = FakeNewsClassifier()
        _classifier.load()
    return _classifier


def predict_fake_news(text: str) -> dict:
    """Convenience function to predict fake news."""
    return get_classifier().predict(text)

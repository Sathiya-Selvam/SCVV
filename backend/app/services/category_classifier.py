"""
Category Classifier Service
Loads trained model and predicts certificate category from OCR text.

Why this module exists:
- Academic: Shows model deployment and inference
- Industry: Reusable service module (best practice)
"""

import joblib
import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging
from sentence_transformers import SentenceTransformer
import numpy as np

from app.core.settings import settings

logger = logging.getLogger(__name__)


class CategoryClassifier:
    """
    Category classifier using sentence embeddings + Logistic Regression.
    
    Academic Note:
    - Uses pre-trained sentence transformer (all-MiniLM-L6-v2)
    - Trained classifier (Logistic Regression) on embeddings
    - Fast inference, good accuracy
    """
    
    def __init__(self, model_dir: Optional[Path] = None):
        """
        Initialize category classifier.
        
        Args:
            model_dir: Directory containing model files (default: settings.model_path)
        """
        if model_dir is None:
            model_dir = Path(settings.model_path)
        
        self.model_dir = Path(model_dir)
        self.embedder = None
        self.classifier = None
        self.label_encoder = None
        self.metadata = {}
        
        # Load models
        self._load_models()
    
    def _load_models(self):
        """Load embedding model, classifier, and label encoder."""
        try:
            # Load metadata
            metadata_path = self.model_dir / "model_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    self.metadata = json.load(f)
                logger.info(f"Loaded metadata: {self.metadata}")
            else:
                logger.warning("Model metadata not found, using defaults")
                self.metadata = {
                    "model_name": "all-MiniLM-L6-v2",
                    "categories": ["community", "income", "birth", "license", "education"]
                }
            
            # Load sentence transformer
            model_name = self.metadata.get("model_name", "all-MiniLM-L6-v2")
            
            # Try loading from local save first
            local_model_path = self.model_dir / "sentence_transformer"
            if local_model_path.exists():
                logger.info(f"Loading embedding model from local: {local_model_path}")
                self.embedder = SentenceTransformer(str(local_model_path))
            else:
                # Load from Hugging Face
                logger.info(f"Loading embedding model from Hugging Face: {model_name}")
                self.embedder = SentenceTransformer(model_name)
            
            # Load classifier
            classifier_path = self.model_dir / "category_classifier.pkl"
            if classifier_path.exists():
                self.classifier = joblib.load(classifier_path)
                logger.info(f"Loaded classifier from: {classifier_path}")
            else:
                raise FileNotFoundError(f"Classifier not found: {classifier_path}")
            
            # Load label encoder
            encoder_path = self.model_dir / "label_encoder.pkl"
            if encoder_path.exists():
                self.label_encoder = joblib.load(encoder_path)
                logger.info(f"Loaded label encoder from: {encoder_path}")
            else:
                raise FileNotFoundError(f"Label encoder not found: {encoder_path}")
            
            logger.info("✅ Category classifier loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise
    
    def predict(self, ocr_text: str) -> Dict[str, Any]:
        """
        Predict category from OCR text.
        
        Args:
            ocr_text: Extracted text from certificate (OCR output)
        
        Returns:
            Dictionary with:
            - category: Predicted category name
            - confidence: Confidence score (0-1)
            - probabilities: All category probabilities
            - embedding: Sentence embedding vector (optional)
        """
        if not ocr_text or not ocr_text.strip():
            return {
                "category": "unknown",
                "confidence": 0.0,
                "probabilities": {},
                "error": "Empty OCR text"
            }
        
        try:
            # Generate embedding
            embedding = self.embedder.encode([ocr_text])
            
            # Predict
            pred_encoded = self.classifier.predict(embedding)[0]
            pred_proba = self.classifier.predict_proba(embedding)[0]
            
            # Decode prediction
            pred_category = self.label_encoder.inverse_transform([pred_encoded])[0]
            confidence = float(pred_proba[pred_encoded])
            
            # Get all probabilities
            categories = self.label_encoder.classes_
            probabilities = {
                cat: float(prob) 
                for cat, prob in zip(categories, pred_proba)
            }
            
            return {
                "category": pred_category,
                "confidence": confidence,
                "probabilities": probabilities,
                "embedding": embedding[0].tolist()  # For SHAP (Step 4e)
            }
        
        except Exception as e:
            logger.error(f"Error predicting category: {e}")
            return {
                "category": "unknown",
                "confidence": 0.0,
                "probabilities": {},
                "error": str(e)
            }
    
    def verify_category(
        self, 
        ocr_text: str, 
        selected_category: str
    ) -> Dict[str, Any]:
        """
        Verify if OCR text matches selected category.
        
        This is the main function used by the verification pipeline.
        
        Args:
            ocr_text: Extracted text from certificate
            selected_category: User-selected category
        
        Returns:
            Dictionary with:
            - status: "correct" or "wrong"
            - predicted_category: Model prediction
            - selected_category: User selection
            - confidence: Prediction confidence
            - match: Whether prediction matches selection
            - explanation: Brief explanation
        """
        prediction = self.predict(ocr_text)
        
        predicted_category = prediction["category"]
        confidence = prediction["confidence"]
        match = predicted_category.lower() == selected_category.lower()
        
        status = "correct" if match else "wrong"
        
        # Generate explanation
        if match:
            explanation = f"Certificate text matches selected category '{selected_category}' (confidence: {confidence:.2%})"
        else:
            explanation = (
                f"Certificate text suggests category '{predicted_category}' "
                f"(confidence: {confidence:.2%}), but user selected '{selected_category}'. "
                f"This may indicate a wrong category selection or document mismatch."
            )
        
        return {
            "status": status,
            "predicted_category": predicted_category,
            "selected_category": selected_category,
            "confidence": confidence,
            "match": match,
            "explanation": explanation,
            "probabilities": prediction["probabilities"],
            "embedding": prediction.get("embedding")  # For SHAP
        }
    
    def get_categories(self) -> list:
        """Get list of supported categories."""
        if self.label_encoder:
            return self.label_encoder.classes_.tolist()
        return self.metadata.get("categories", [])


# Global instance (loaded on startup)
_classifier_instance: Optional[CategoryClassifier] = None


def get_classifier() -> CategoryClassifier:
    """
    Get or create category classifier instance (singleton pattern).
    
    Why singleton:
    - Academic: Shows understanding of resource management
    - Industry: Avoids reloading models on every request (performance)
    """
    global _classifier_instance
    
    if _classifier_instance is None:
        try:
            _classifier_instance = CategoryClassifier()
        except Exception as e:
            logger.error(f"Failed to initialize category classifier: {e}")
            raise
    
    return _classifier_instance


def predict_category(ocr_text: str) -> Dict[str, Any]:
    """
    Convenience function to predict category.
    
    Args:
        ocr_text: Extracted text from certificate
    
    Returns:
        Prediction dictionary
    """
    classifier = get_classifier()
    return classifier.predict(ocr_text)


def verify_category(ocr_text: str, selected_category: str) -> Dict[str, Any]:
    """
    Convenience function to verify category.
    
    Args:
        ocr_text: Extracted text from certificate
        selected_category: User-selected category
    
    Returns:
        Verification result dictionary
    """
    classifier = get_classifier()
    return classifier.verify_category(ocr_text, selected_category)

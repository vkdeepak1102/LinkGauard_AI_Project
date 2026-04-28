import os
import joblib
import json
import numpy as np
from typing import Dict, Any, List
from app.core.logger import setup_logger

logger = setup_logger(__name__)

# Default feature order (will be loaded from JSON if available)
DEFAULT_FEATURE_ORDER = [
    "url_len", "@", "?", "-", "=", ".", "#", "%", "+", "$", "!", "*", ",", "//",
    "digits", "letters", "abnormal_url", "https", "Shortining_Service", "having_ip_address",
    "phish_urgency_words", "phish_security_words", "phish_brand_mentions", "phish_brand_hijack",
    "phish_multiple_subdomains", "phish_long_path", "phish_many_params", "phish_suspicious_tld",
    "phish_adv_exact_brand_match", "phish_adv_brand_in_subdomain", "phish_adv_brand_in_path",
    "phish_adv_hyphen_count", "phish_adv_number_count", "phish_adv_suspicious_tld",
    "phish_adv_long_domain", "phish_adv_many_subdomains", "phish_adv_encoded_chars",
    "phish_adv_path_keywords", "phish_adv_has_redirect", "phish_adv_many_params",
    "path_has_hacked_terms", "suspicious_extension", "path_underscore_count", "is_gov_edu"
]

# Label mapping for grouped classification
LABEL_NAMES = {
    0: 'benign',
    1: 'social', 
    2: 'malware'
}


def _load_feature_order() -> List[str]:
    """Load feature order from saved JSON or use default."""
    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ml_models'))
    feature_path = os.path.join(models_dir, 'feature_order.json')
    
    if os.path.exists(feature_path):
        try:
            with open(feature_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load feature_order.json: {e}")
    
    return DEFAULT_FEATURE_ORDER


FEATURE_ORDER = _load_feature_order()


class MLService:
    def __init__(self):
        models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ml_models'))
        rf_path = os.path.join(models_dir, 'random_forest.joblib')
        dt_path = os.path.join(models_dir, 'decision_tree.joblib')

        self.rf_model = self._load(rf_path, 'Random Forest')
        self.dt_model = self._load(dt_path, 'Decision Tree')
        
        self.num_classes = 3  # 0=benign, 1=social, 2=malware

    def _load(self, path: str, name: str):
        if os.path.exists(path):
            try:
                return joblib.load(path)
            except Exception as e:
                logger.error(f"Error loading {name} model: {e}")
        else:
            logger.warning(f"{name} model not found at {path}")
        return None

    def predict(self, features: Dict[str, Any]) -> Dict[str, float]:
        """
        Takes lexical features and returns malicious probability scores.
        Returns format compatible with url_service.py: {model_name: probability}
        
        For grouped classification:
        - Returns probability of malware (class 2) as the "malicious" score
        - This maintains backward compatibility with url_service.py
        """
        try:
            # Build feature vector in correct order
            feature_vector = np.array([features.get(f, 0) for f in FEATURE_ORDER]).reshape(1, -1)
            predictions = {}

            if self.rf_model:
                rf_proba = self.rf_model.predict_proba(feature_vector)[0]
                # Return probability of malicious (social + malware combined)
                # For simplicity, use max of social or malware class probability
                malicious_prob = max(rf_proba[1], rf_proba[2])  # social or malware
                predictions['random_forest'] = float(malicious_prob)

            if self.dt_model:
                dt_proba = self.dt_model.predict_proba(feature_vector)[0]
                malicious_prob = max(dt_proba[1], dt_proba[2])
                predictions['decision_tree'] = float(malicious_prob)

            return predictions
        except Exception as e:
            logger.error(f"Error during prediction: {e}", exc_info=True)
            return {}

    def predict_detailed(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns detailed multi-class predictions.
        Use this for detailed analysis when needed.
        """
        try:
            feature_vector = np.array([features.get(f, 0) for f in FEATURE_ORDER]).reshape(1, -1)
            predictions = {}

            if self.rf_model:
                rf_proba = self.rf_model.predict_proba(feature_vector)[0]
                predictions['random_forest'] = {
                    'probabilities': {
                        'benign': float(rf_proba[0]),
                        'social': float(rf_proba[1]),
                        'malware': float(rf_proba[2])
                    },
                    'predicted_class': int(np.argmax(rf_proba)),
                    'predicted_label': LABEL_NAMES.get(np.argmax(rf_proba), 'unknown')
                }

            if self.dt_model:
                dt_proba = self.dt_model.predict_proba(feature_vector)[0]
                predictions['decision_tree'] = {
                    'probabilities': {
                        'benign': float(dt_proba[0]),
                        'social': float(dt_proba[1]),
                        'malware': float(dt_proba[2])
                    },
                    'predicted_class': int(np.argmax(dt_proba)),
                    'predicted_label': LABEL_NAMES.get(np.argmax(dt_proba), 'unknown')
                }

            return predictions
        except Exception as e:
            logger.error(f"Error during prediction: {e}", exc_info=True)
            return {}


# ── Singleton ─────────────────────────────────────────────────────────────────
_ml_service_instance: MLService | None = None


def get_ml_service() -> MLService:
    """Returns the shared MLService singleton (loaded once at startup)."""
    global _ml_service_instance
    if _ml_service_instance is None:
        _ml_service_instance = MLService()
    return _ml_service_instance
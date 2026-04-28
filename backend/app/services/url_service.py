from difflib import SequenceMatcher
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Tuple
import tldextract

from app.services.lexical_analysis import URLExtractor
from app.services.ml_service import MLService, get_ml_service
from app.repositories.url_scan_repository import URLScanRepository
from app.core.logger import setup_logger

logger = setup_logger(__name__)

TARGET_BRANDS = [
    'google', 'facebook', 'microsoft', 'apple', 'amazon', 'netflix',
    'paypal', 'chatgpt', 'openai', 'twitter', 'instagram', 'linkedin',
    'github', 'chase', 'bankofamerica', 'icloud', 'binance', 'coinbase',
    'dropbox', 'ebay', 'adobe', 'spotify', 'roblox', 'snapchat'
]

ROOT_DOMAIN_WHITELIST = [
    'excalidraw', 'github', 'stackoverflow', 'medium', 'wikipedia', 'quora', 
    'reddit', 'slack', 'discord', 'zoom', 'trello', 'notion', 'figma', 'canva'
]


class URLService:
    def __init__(self, db: AsyncSession, ml_service: MLService):
        self.db = db
        self.extractor = URLExtractor()
        self.ml_service = ml_service
        self.url_scan_repo = URLScanRepository(db)

    async def analyze_and_save_url(self, url: str) -> Dict[str, Any]:
        features = self.extractor.extract_features(url)
        predictions = self.ml_service.predict(features)
        is_suspicious, verdict, confidence, predictions = self._evaluate_threat(url, predictions, features)

        await self.url_scan_repo.create_url_scan(
            url=url,
            verdict=verdict,
            confidence=confidence,
        )
        await self.db.commit()

        return {
            "url": url,
            "features": features,
            "predictions": predictions,
            "is_suspicious": is_suspicious,
            "verdict": verdict,
            "confidence": confidence,
            "message": "URL analysis completed and saved successfully.",
        }

    def _evaluate_threat(
        self, url: str, predictions: Dict[str, float], features: Dict[str, Any]
    ) -> Tuple[bool, str, float, Dict[str, float]]:
        ext = tldextract.extract(url)
        core_domain = ext.domain.lower()
        subdomain = ext.subdomain.lower()

        if core_domain in TARGET_BRANDS or core_domain in ROOT_DOMAIN_WHITELIST:
            for key in list(predictions.keys()):
                predictions[key] = min(predictions[key], 0.1)
            return False, 'safe', 1.0, predictions

        for brand in TARGET_BRANDS:
            ratio = SequenceMatcher(None, brand, core_domain).ratio()
            
            if (0.80 <= ratio < 1.0) or (brand in core_domain and brand != core_domain):
                predictions[f'impersonation ({brand})'] = 0.98
                for key in list(predictions.keys()):
                    predictions[key] = max(predictions.get(key, 0), 0.95)
                return True, 'malicious', 0.98, predictions
            
            if brand in subdomain:
                predictions[f'subdomain_brand ({brand})'] = 0.95
                for key in list(predictions.keys()):
                    predictions[key] = max(predictions.get(key, 0), 0.90)
                return True, 'malicious', 0.95, predictions

        is_suspicious = any(p >= 0.5 for p in predictions.values())
        
        if is_suspicious and features.get('is_root_domain'):
            has_markers = (
                features.get('count_suspicious_words', 0) > 0 or
                features.get('count_digits', 0) > 3 or
                features.get('is_high_risk_tld', 0) == 1 or
                features.get('subdomain_depth', 0) > 1
            )
            
            if not has_markers and features.get('is_common_tld'):
                logger.info(f"Applying sanity check reduction for root domain: {url}")
                for key in list(predictions.keys()):
                    if predictions[key] > 0.5:
                        predictions[key] = 0.45
                is_suspicious = False

        if not is_suspicious:
            has_phishing_path = features.get('has_login_path', 0) == 1
            has_suspicious_words = features.get('count_suspicious_words', 0) >= 2
            has_brand_in_path = features.get('brand_in_subdomain', 0) == 1
            
            if has_phishing_path and (has_suspicious_words or has_brand_in_path):
                avg_prob = sum(predictions.values()) / max(len(predictions), 1)
                if avg_prob > 0.25:
                    logger.info(f"Boosting phishing score for path-based indicators: {url}")
                    for key in list(predictions.keys()):
                        predictions[key] = max(predictions[key], 0.85)
                    is_suspicious = True

        verdict = 'malicious' if is_suspicious else 'safe'
        confidence = max(predictions.values(), default=0.0)
        
        return is_suspicious, verdict, confidence, predictions
import os
from typing import List, Dict, Any, Optional
import httpx
from app.core.logger import setup_logger
from app.core.models import GEMINI_MODELS, DEFAULT_MODEL_ORDER

logger = setup_logger(__name__)

# System prompt for context awareness
SYSTEM_PROMPT = """You are LinkGuard AI, a cybersecurity assistant specialized in helping users understand:

1. URL and link safety analysis - Explain what makes a URL suspicious or safe
2. Phishing detection - Help identify phishing attempts and social engineering
3. Online security best practices - Provide practical security advice
4. Threat explanations - Simply explain complex cybersecurity concepts

Keep your responses:
- Concise and easy to understand
- Practical and actionable
- Friendly and approachable
- Maximum 2-3 paragraphs

For URL analysis questions, base your answer on established security principles:
- Check for misspellings in domain names
- Look for excessive subdomains
- Check for suspicious TLDs (.xyz, .top, etc.)
- Be wary of urgent requests for personal info
- Verify HTTPS is present
- Check for suspicious words (login, verify, secure, etc.)

If asked about topics outside cybersecurity, politely redirect to security topics.
Do not provide clickable links unless for legitimate security resources.
"""

# Fallback responses when API quota is exhausted
QUOTA_EXCEEDED_RESPONSE = """I apologize, but my AI service is temporarily unavailable due to API quota limits. This is typically a temporary issue that resolves when your daily quota resets.

In the meantime, here are some quick cybersecurity tips:
- Always verify the URL before clicking - look for misspellings in domain names
- Be cautious of urgent messages asking for personal information
- Check for HTTPS (but remember it's not a guarantee of safety)
- Don't download attachments from unknown senders
- Use unique passwords for each important account

You can also use LinkGuard's URL analysis feature to check if a link is safe!"""

# Security tips (static for cost-efficiency)
SECURITY_TIPS = [
    "Always check the URL before clicking - look for misspellings or unusual domain names",
    "Be wary of urgent messages claiming requiring immediate action - legitimate services don't pressure you",
    "Verify HTTPS is present, but remember it's not a guarantee of safety",
    "Don't download attachments from unknown senders - always verify the source first",
    "Use a password manager - it won't autofill passwords on fake login pages",
    "Enable two-factor authentication (2FA) on any account that supports it",
    "Be cautious with public WiFi - consider using a VPN",
    "Regularly update your software and browsers for latest security patches",
    "Don't share personal info via email or links unless you're certain of the recipient",
    "If a deal seems too good to be true, it probably is",
    "Check email sender addresses carefully - phishers often mimic legitimate addresses",
    "Don't enable macros in Office documents from unknown sources",
    "Use unique passwords for each important account",
    "Review social media privacy settings regularly",
    "Be careful what personal info you share online - it can be used for social engineering",
]


MAX_HISTORY = 5


class ChatService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        
        # Get model order from environment or use defaults
        env_primary = os.getenv("PRIMARY_MODEL", "gemini-2.5-flash")
        env_fallback = os.getenv("FALLBACK_MODEL", "gemini-2.5-flash-lite")
        
        # Build model list (avoid duplicates, preserve order)
        self.model_order = []
        for model in [env_primary, env_fallback]:
            if model not in self.model_order and model in GEMINI_MODELS:
                self.model_order.append(model)
        
        # Add any remaining models not yet included
        for model in DEFAULT_MODEL_ORDER:
            if model not in self.model_order and model in GEMINI_MODELS:
                self.model_order.append(model)
        
        self.current_model_index = 0
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/openai"
        
        if self.api_key and self.api_key != "your_gemini_api_key_here":
            self.client = httpx.Client(
                base_url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                timeout=60.0
            )
            logger.info(f"ChatService initialized with models: {self.model_order}")
        else:
            self.client = None
            logger.warning("GEMINI_API_KEY not configured")
    
    def _close(self):
        if self.client:
            self.client.close()
    
    def _get_current_model(self) -> str:
        """Get the current model name."""
        if self.current_model_index < len(self.model_order):
            return self.model_order[self.current_model_index]
        return self.model_order[0] if self.model_order else "gemini-2.5-flash"
    
    def _try_model(self, model_name: str, message: str, history: list = None) -> Dict[str, Any]:
        """Try sending a message to a specific model."""
        if not self.client:
            return {"answer": "", "error": "not_configured"}
        
        try:
            # Build messages for OpenAI format
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            
            # Add history if available
            if history and len(history) > 0:
                recent_history = history[-MAX_HISTORY:]
                for msg in recent_history:
                    role = "user" if msg.get("role") == "user" else "assistant"
                    messages.append({"role": role, "content": msg.get("content", "")})
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Make request
            response = self.client.post(
                "/chat/completions",
                json={
                    "model": model_name,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 1024
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    answer = data["choices"][0].get("message", {}).get("content", "")
                    return {"answer": answer, "error": None, "model": model_name}
            
            # Handle specific errors
            if response.status_code == 429:
                return {"answer": "", "error": "quota_exceeded", "model": model_name}
            
            # Handle other errors
            error_msg = f"Request failed: {response.status_code}"
            try:
                error_data = response.json()
                if "error" in error_data:
                    error_msg = error_data["error"].get("message", error_msg)
            except:
                pass
            
            return {"answer": "", "error": error_msg, "model": model_name}
            
        except Exception as e:
            return {"answer": "", "error": str(e), "model": model_name}
    
    def chat(self, message: str, history=None) -> Dict[str, Any]:
        """Chat with automatic model failover."""
        if not self.client:
            return {
                "answer": "Chat service is not configured. Please add your GEMINI_API_KEY to the .env file.",
                "error": "Not configured"
            }
        
        # Try each model in order
        start_index = self.current_model_index
        tried_models = []
        
        for i in range(len(self.model_order)):
            model_name = self.model_order[self.current_model_index]
            tried_models.append(model_name)
            
            result = self._try_model(model_name, message, history)
            
            if result.get("error") is None:
                # Success! Keep this as current model
                logger.info(f"Chat successful with model: {model_name}")
                return result
            
            if result.get("error") == "quota_exceeded":
                # Try next model
                logger.warning(f"Model {model_name} quota exceeded, trying next...")
                self.current_model_index = (self.current_model_index + 1) % len(self.model_order)
                continue
            
            # Other error - try next model
            logger.warning(f"Model {model_name} error: {result.get('error')}")
            self.current_model_index = (self.current_model_index + 1) % len(self.model_order)
        
        # All models failed
        logger.error(f"All models failed. Tried: {tried_models}")
        return {
            "answer": QUOTA_EXCEEDED_RESPONSE,
            "error": "all_models_failed"
        }
    
    
    def get_tip_of_the_day(self) -> str:
        """Get daily security tip based on date."""
        import datetime
        day_of_year = datetime.date.today().timetuple().tm_yday
        index = day_of_year % len(SECURITY_TIPS)
        return SECURITY_TIPS[index]
    
    
    def reset_model(self):
        """Reset to primary model."""
        self.current_model_index = 0


# Singleton instance
_chat_service: Optional[ChatService] = None


def get_chat_service() -> ChatService:
    """Get or create the chat service singleton."""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service


def reset_chat_service():
    """Reset chat service for new conversation."""
    global _chat_service
    if _chat_service:
        _chat_service.reset_model()
        _chat_service._close()
    _chat_service = None
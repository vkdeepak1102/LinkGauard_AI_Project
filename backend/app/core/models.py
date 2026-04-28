# Gemini model configurations
# Order matters for fallback - first available model will be used

GEMINI_MODELS = {
    "gemini-2.5-flash": {
        "name": "Gemini 2.5 Flash",
        "description": "Best price-performance model for low-latency tasks",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai",
        "supports_system": True,
    },
    "gemini-2.5-flash-lite": {
        "name": "Gemini 2.5 Flash-Lite",
        "description": "Fastest and most budget-friendly model",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai",
        "supports_system": True,
    },
    "gemini-2.0-flash": {
        "name": "Gemini 2.0 Flash",
        "description": "Second generation workhorse model with 1M token context",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai",
        "supports_system": True,
    },
    "gemini-2.0-flash-lite": {
        "name": "Gemini 2.0 Flash-Lite",
        "description": "Fast and cost-efficient model",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai",
        "supports_system": True,
    },
}

# Default model order (tried first to last fallback)
DEFAULT_MODEL_ORDER = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite", 
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]


def get_model_config(model_name: str) -> dict:
    """Get configuration for a specific model."""
    return GEMINI_MODELS.get(model_name, GEMINI_MODELS.get("gemini-2.5-flash"))


def get_available_models() -> list:
    """Get list of available model names."""
    return list(GEMINI_MODELS.keys())
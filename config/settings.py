"""
Configuration settings for the Fake News Detection System.
All configurable parameters are centralized here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ===========================================
# Base Paths
# ===========================================
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "ml" / "models"

# ===========================================
# Flask Configuration
# ===========================================
class FlaskConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    
    # Cache configuration (FileSystem backend - user's choice)
    CACHE_TYPE = "FileSystemCache"
    CACHE_DIR = str(BASE_DIR / ".cache")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_TTL", 3600))

# ===========================================
# API Keys
# ===========================================
class APIConfig:
    NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
    GOOGLE_FACTCHECK_API_KEY = os.getenv("GOOGLE_FACTCHECK_API_KEY", "")

# ===========================================
# ML Model Configuration
# ===========================================
class MLConfig:
    MODEL_DIR = MODEL_DIR
    MODEL_PATH = MODEL_DIR / "classifier.pkl"
    VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"
    
    # TF-IDF Settings (configurable as per requirements)
    TFIDF_MAX_FEATURES = 10000
    TFIDF_NGRAM_RANGE = (1, 2)  # unigrams and bigrams
    TFIDF_MIN_DF = 2  # minimum document frequency

# ===========================================
# Input Validation Settings
# ===========================================
class ValidationConfig:
    MIN_WORD_COUNT = 5  # Lowered to accept short factual claims
    MIN_ALPHABETIC_RATIO = 0.70

# ===========================================
# Scoring Weights (for credibility aggregation)
# ===========================================
class ScoringConfig:
    # Default weights for final score calculation
    # These can be adjusted based on experimentation
    WEIGHT_ML_SCORE = 0.35
    WEIGHT_SOURCE_CREDIBILITY = 0.20
    WEIGHT_WEB_CORROBORATION = 0.20
    WEIGHT_FACT_CHECK = 0.15
    WEIGHT_FRESHNESS = 0.10
    
    # Freshness decay settings
    FRESHNESS_DECAY_DAYS = 30  # News older than this gets lower scores

"""
Constants for the Fake News Detection System.
Includes keyword lists, trusted sources, and other static data.
"""

# ===========================================
# Suspicious Phrases (Rule-based NLP)
# ===========================================
# These phrases often appear in fake/clickbait news
SUSPICIOUS_PHRASES = [
    # Clickbait patterns
    "you won't believe",
    "shocking truth",
    "what they don't want you to know",
    "doctors hate this",
    "one weird trick",
    "this will blow your mind",
    "breaking news exclusive",
    "secret revealed",
    "they don't want you to see this",
    "mainstream media won't tell you",
    
    # Sensationalism
    "exposed",
    "bombshell",
    "destroyed",
    "slams",
    "rips",
    "goes viral",
    "breaking",
    "urgent",
    "alert",
    
    # Unverified claims
    "sources say",
    "reportedly",
    "allegedly",
    "rumor has it",
    "insider reveals",
    "leaked documents show",
    
    # Fear-inducing
    "warning",
    "danger",
    "threat",
    "crisis",
    "emergency",
    
    # Emotional manipulation
    "heartbreaking",
    "devastating",
    "miracle",
    "amazing",
    "incredible",
    "unbelievable",
]

# ===========================================
# Trusted News Sources
# ===========================================
TRUSTED_SOURCES = [
    # Major Wire Services
    "reuters.com",
    "apnews.com",
    "afp.com",
    
    # Major Newspapers
    "nytimes.com",
    "washingtonpost.com",
    "theguardian.com",
    "bbc.com",
    "bbc.co.uk",
    "cnn.com",
    "npr.org",
    "wsj.com",
    "economist.com",
    "ft.com",
    
    # Fact-checkers
    "snopes.com",
    "factcheck.org",
    "politifact.com",
    "fullfact.org",
]

# ===========================================
# Known Misinformation Sources
# ===========================================
MISINFORMATION_SOURCES = [
    # Note: This list should be maintained and updated
    # Examples of domains known for misinformation
    "infowars.com",
    "naturalnews.com",
    "beforeitsnews.com",
    "worldnewsdailyreport.com",
    "yournewswire.com",
]

# ===========================================
# Neutral/Unknown Source Score
# ===========================================
SOURCE_SCORES = {
    "trusted": 0.9,
    "misinformation": 0.1,
    "unknown": 0.5,
}

# ===========================================
# Fact Check Ratings Mapping
# ===========================================
FACTCHECK_RATINGS = {
    # Google Fact Check API rating mappings
    "true": 1.0,
    "mostly true": 0.8,
    "half true": 0.5,
    "mostly false": 0.3,
    "false": 0.1,
    "pants on fire": 0.0,
}

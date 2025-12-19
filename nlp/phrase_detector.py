"""
Suspicious Phrase Detection Module.
Rule-based NLP for detecting clickbait and manipulation patterns.
"""

import re
from typing import List, Tuple
from config.constants import SUSPICIOUS_PHRASES


class PhraseDetector:
    """
    Detects suspicious phrases commonly found in fake news.
    
    Uses pattern matching to identify:
    - Clickbait language
    - Emotional manipulation
    - Unverified claim indicators
    - Sensationalism
    """
    
    def __init__(self, custom_phrases: List[str] = None):
        """
        Initialize the detector.
        
        Args:
            custom_phrases: Optional list of additional phrases to detect
        """
        self.phrases = list(SUSPICIOUS_PHRASES)
        
        if custom_phrases:
            self.phrases.extend(custom_phrases)
        
        # Compile patterns for efficiency
        self._patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> List[Tuple[re.Pattern, str]]:
        """Compile regex patterns for each phrase."""
        patterns = []
        for phrase in self.phrases:
            # Create word-boundary pattern for exact matching
            pattern = re.compile(
                r'\b' + re.escape(phrase.lower()) + r'\b',
                re.IGNORECASE
            )
            patterns.append((pattern, phrase))
        return patterns
    
    def detect(self, text: str) -> dict:
        """
        Detect suspicious phrases in text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with detected phrases and analysis
        """
        if not text:
            return {
                "found": [],
                "count": 0,
                "score": 1.0,  # No text = neutral
                "severity": "none"
            }
        
        text_lower = text.lower()
        found_phrases = []
        
        for pattern, phrase in self._patterns:
            matches = pattern.findall(text_lower)
            if matches:
                # Find positions for highlighting
                for match in pattern.finditer(text):
                    found_phrases.append({
                        "phrase": phrase,
                        "matched_text": match.group(),
                        "start": match.start(),
                        "end": match.end()
                    })
        
        # Calculate suspicion score (more phrases = lower credibility)
        count = len(found_phrases)
        
        if count == 0:
            score = 1.0
            severity = "none"
        elif count <= 2:
            score = 0.8
            severity = "low"
        elif count <= 5:
            score = 0.5
            severity = "medium"
        else:
            score = 0.2
            severity = "high"
        
        return {
            "found": found_phrases,
            "count": count,
            "score": score,  # 1.0 = clean, 0.0 = very suspicious
            "severity": severity,
            "unique_phrases": list(set(p["phrase"] for p in found_phrases))
        }
    
    def get_explanation(self, detection_result: dict) -> str:
        """
        Generate human-readable explanation of findings.
        
        Args:
            detection_result: Output from detect()
            
        Returns:
            Explanation string
        """
        count = detection_result["count"]
        severity = detection_result["severity"]
        unique = detection_result.get("unique_phrases", [])
        
        if count == 0:
            return "No suspicious phrases detected."
        
        explanation = f"Found {count} suspicious phrase"
        if count > 1:
            explanation += "s"
        
        explanation += f" ({severity} severity)"
        
        if unique:
            examples = unique[:3]  # Show max 3 examples
            explanation += f": {', '.join(examples)}"
            if len(unique) > 3:
                explanation += f", and {len(unique) - 3} more"
        
        return explanation


class AllCapsDetector:
    """Detects excessive use of ALL CAPS (common in clickbait)."""
    
    @staticmethod
    def detect(text: str) -> dict:
        """
        Analyze ALL CAPS usage.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with caps analysis
        """
        if not text:
            return {"caps_ratio": 0.0, "excessive": False, "score": 1.0}
        
        words = text.split()
        if not words:
            return {"caps_ratio": 0.0, "excessive": False, "score": 1.0}
        
        # Count fully capitalized words (3+ letters)
        caps_words = [w for w in words if w.isupper() and len(w) >= 3]
        caps_ratio = len(caps_words) / len(words)
        
        # More than 10% caps is suspicious
        excessive = caps_ratio > 0.10
        
        # Score: 1.0 = no caps, 0.5 = excessive
        score = 1.0 if not excessive else 0.5
        
        return {
            "caps_ratio": round(caps_ratio, 3),
            "caps_count": len(caps_words),
            "excessive": excessive,
            "score": score
        }


class ExclamationDetector:
    """Detects excessive exclamation marks (common in sensationalism)."""
    
    @staticmethod
    def detect(text: str) -> dict:
        """
        Analyze exclamation usage.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with exclamation analysis
        """
        if not text:
            return {"count": 0, "excessive": False, "score": 1.0}
        
        count = text.count('!')
        sentences = len([s for s in text.split('.') if s.strip()])
        
        if sentences == 0:
            sentences = 1
        
        ratio = count / sentences
        
        # More than 0.5 per sentence is suspicious
        excessive = ratio > 0.5 or count > 3
        
        score = 1.0 if not excessive else 0.6
        
        return {
            "count": count,
            "per_sentence": round(ratio, 2),
            "excessive": excessive,
            "score": score
        }


def analyze_text_patterns(text: str) -> dict:
    """
    Run all pattern-based analysis on text.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Combined analysis results
    """
    phrase_detector = PhraseDetector()
    
    phrase_result = phrase_detector.detect(text)
    caps_result = AllCapsDetector.detect(text)
    exclamation_result = ExclamationDetector.detect(text)
    
    # Combine scores
    combined_score = (
        phrase_result["score"] * 0.6 +
        caps_result["score"] * 0.2 +
        exclamation_result["score"] * 0.2
    )
    
    return {
        "suspicious_phrases": phrase_result,
        "all_caps": caps_result,
        "exclamations": exclamation_result,
        "combined_score": round(combined_score, 3),
        "explanation": phrase_detector.get_explanation(phrase_result)
    }

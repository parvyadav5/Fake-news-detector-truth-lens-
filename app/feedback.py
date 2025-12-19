"""
User Feedback Collection Module.
Stores user corrections for model retraining.
"""

import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional

# Feedback storage path
FEEDBACK_DIR = Path(__file__).parent.parent / "data" / "feedback"
FEEDBACK_FILE = FEEDBACK_DIR / "user_feedback.jsonl"


class FeedbackCollector:
    """
    Collects and stores user feedback for model improvement.
    
    Stores:
    - Original text
    - Model's prediction
    - User's correction
    - Timestamp
    """
    
    def __init__(self):
        """Initialize the feedback collector."""
        self._ensure_storage_exists()
    
    def _ensure_storage_exists(self):
        """Create feedback storage directory if needed."""
        FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)
        if not FEEDBACK_FILE.exists():
            FEEDBACK_FILE.touch()
    
    def _hash_text(self, text: str) -> str:
        """Create a hash of the text for deduplication."""
        return hashlib.md5(text.encode()).hexdigest()[:12]
    
    def save_feedback(
        self,
        text: str,
        model_verdict: str,
        model_confidence: float,
        user_feedback: str,  # "correct", "wrong_should_be_real", "wrong_should_be_fake"
        credibility_score: int
    ) -> dict:
        """
        Save user feedback to storage.
        
        Args:
            text: Original analyzed text
            model_verdict: What the model predicted (REAL/FAKE/UNCERTAIN)
            model_confidence: Model's confidence score
            user_feedback: User's correction
            credibility_score: The credibility score shown to user
            
        Returns:
            Success/failure status
        """
        try:
            # Determine corrected label
            if user_feedback == "correct":
                corrected_label = model_verdict
            elif user_feedback == "wrong_should_be_real":
                corrected_label = "REAL"
            elif user_feedback == "wrong_should_be_fake":
                corrected_label = "FAKE"
            else:
                corrected_label = None
            
            feedback_entry = {
                "id": self._hash_text(text),
                "timestamp": datetime.now().isoformat(),
                "text": text[:1000],  # Limit text length
                "text_length": len(text),
                "model_verdict": model_verdict,
                "model_confidence": round(model_confidence, 3),
                "credibility_score": credibility_score,
                "user_feedback": user_feedback,
                "corrected_label": corrected_label,
                "is_correction": user_feedback != "correct"
            }
            
            # Append to JSONL file
            with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(feedback_entry) + "\n")
            
            return {
                "success": True,
                "message": "Thank you for your feedback!",
                "feedback_id": feedback_entry["id"]
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_feedback_stats(self) -> dict:
        """Get statistics about collected feedback."""
        try:
            if not FEEDBACK_FILE.exists():
                return {"total": 0, "corrections": 0, "correct": 0}
            
            total = 0
            corrections = 0
            correct = 0
            
            with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        total += 1
                        entry = json.loads(line)
                        if entry.get("is_correction"):
                            corrections += 1
                        else:
                            correct += 1
            
            return {
                "total": total,
                "corrections": corrections,
                "correct": correct,
                "correction_rate": round(corrections / total * 100, 1) if total > 0 else 0
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_corrections_for_retraining(self) -> list:
        """
        Get all corrections in a format suitable for retraining.
        
        Returns:
            List of dicts with 'text' and 'label' (0=Fake, 1=Real)
        """
        corrections = []
        
        try:
            with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        if entry.get("is_correction") and entry.get("corrected_label"):
                            corrections.append({
                                "text": entry["text"],
                                "label": 1 if entry["corrected_label"] == "REAL" else 0
                            })
        except:
            pass
        
        return corrections


# Singleton instance
_collector: Optional[FeedbackCollector] = None


def get_feedback_collector() -> FeedbackCollector:
    """Get or create the singleton feedback collector."""
    global _collector
    if _collector is None:
        _collector = FeedbackCollector()
    return _collector


def save_user_feedback(
    text: str,
    model_verdict: str,
    model_confidence: float,
    user_feedback: str,
    credibility_score: int
) -> dict:
    """Convenience function to save feedback."""
    return get_feedback_collector().save_feedback(
        text, model_verdict, model_confidence, user_feedback, credibility_score
    )

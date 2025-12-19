"""
Freshness Scoring Module.
Calculates time-based credibility scores for news articles.
"""

from datetime import datetime, timezone
from typing import Optional, Union
from dateutil import parser as date_parser

from config.settings import ScoringConfig


class FreshnessCalculator:
    """
    Calculates freshness scores based on article age.
    
    Newer articles get higher scores, older ones decay.
    """
    
    def __init__(self, decay_days: int = None):
        """
        Initialize the calculator.
        
        Args:
            decay_days: Days after which score starts decaying significantly
        """
        self.decay_days = decay_days or ScoringConfig.FRESHNESS_DECAY_DAYS
    
    def calculate(self, publish_date: Union[str, datetime, None]) -> dict:
        """
        Calculate freshness score for a publish date.
        
        Args:
            publish_date: Article publish date (ISO string or datetime)
            
        Returns:
            Dictionary with score and analysis
        """
        if not publish_date:
            return {
                "score": 0.5,  # Neutral if no date
                "days_old": None,
                "status": "unknown",
                "explanation": "Publish date not available"
            }
        
        try:
            # Parse date if string
            if isinstance(publish_date, str):
                dt = date_parser.parse(publish_date)
            else:
                dt = publish_date
            
            # Make timezone-aware if not
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            
            # Calculate age
            now = datetime.now(timezone.utc)
            age = now - dt
            days_old = age.days
            
            # Handle future dates (error in extraction)
            if days_old < 0:
                return {
                    "score": 0.5,
                    "days_old": days_old,
                    "status": "error",
                    "explanation": "Publish date is in the future (extraction error)"
                }
            
            # Calculate score with decay
            score = self._decay_function(days_old)
            status = self._get_status(days_old)
            
            return {
                "score": round(score, 3),
                "days_old": days_old,
                "status": status,
                "publish_date": dt.isoformat(),
                "explanation": self._get_explanation(days_old, status)
            }
            
        except Exception as e:
            return {
                "score": 0.5,
                "days_old": None,
                "status": "error",
                "explanation": f"Could not parse date: {str(e)}"
            }
    
    def _decay_function(self, days_old: int) -> float:
        """
        Calculate decay score.
        
        Uses exponential decay with configurable half-life.
        Score = 1.0 for today, decays to ~0.5 at decay_days
        """
        if days_old <= 0:
            return 1.0
        
        # Exponential decay: score = e^(-days / decay_constant)
        import math
        decay_constant = self.decay_days / math.log(2)  # Half-life
        score = math.exp(-days_old / decay_constant)
        
        # Minimum score of 0.1 (old news isn't worthless)
        return max(0.1, score)
    
    def _get_status(self, days_old: int) -> str:
        """Get human-readable status."""
        if days_old <= 1:
            return "breaking"
        elif days_old <= 7:
            return "recent"
        elif days_old <= 30:
            return "current"
        elif days_old <= 90:
            return "dated"
        else:
            return "old"
    
    def _get_explanation(self, days_old: int, status: str) -> str:
        """Generate explanation string."""
        if days_old == 0:
            return "Published today (breaking news)"
        elif days_old == 1:
            return "Published yesterday"
        elif days_old < 7:
            return f"Published {days_old} days ago (recent)"
        elif days_old < 30:
            weeks = days_old // 7
            return f"Published {weeks} week{'s' if weeks > 1 else ''} ago"
        elif days_old < 365:
            months = days_old // 30
            return f"Published {months} month{'s' if months > 1 else ''} ago ({status})"
        else:
            years = days_old // 365
            return f"Published {years} year{'s' if years > 1 else ''} ago (outdated)"


def calculate_freshness(publish_date: Union[str, datetime, None]) -> dict:
    """Convenience function to calculate freshness."""
    calculator = FreshnessCalculator()
    return calculator.calculate(publish_date)

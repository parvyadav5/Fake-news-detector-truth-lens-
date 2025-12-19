"""
Source and Author Credibility Scoring Module.
Evaluates credibility based on source reputation.
"""

from typing import Optional
from urllib.parse import urlparse

from config.constants import TRUSTED_SOURCES, MISINFORMATION_SOURCES, SOURCE_SCORES


class CredibilityScorer:
    """
    Scores source and author credibility.
    
    Evaluates:
    - Domain reputation (trusted vs misinformation)
    - Author verification (if available)
    """
    
    def __init__(self):
        """Initialize the scorer."""
        self.trusted = set(TRUSTED_SOURCES)
        self.misinformation = set(MISINFORMATION_SOURCES)
    
    def score_source(self, domain: str = None, url: str = None) -> dict:
        """
        Score the credibility of a news source.
        
        Args:
            domain: Domain name (e.g., "nytimes.com")
            url: Full URL (domain will be extracted)
            
        Returns:
            Dictionary with score and analysis
        """
        # Extract domain from URL if needed
        if not domain and url:
            domain = self._extract_domain(url)
        
        if not domain:
            return {
                "score": SOURCE_SCORES["unknown"],
                "category": "unknown",
                "domain": None,
                "explanation": "Source domain not available"
            }
        
        domain = domain.lower().replace("www.", "")
        
        # Check against lists
        if self._is_in_list(domain, self.trusted):
            return {
                "score": SOURCE_SCORES["trusted"],
                "category": "trusted",
                "domain": domain,
                "explanation": f"{domain} is a trusted news source"
            }
        
        if self._is_in_list(domain, self.misinformation):
            return {
                "score": SOURCE_SCORES["misinformation"],
                "category": "misinformation",
                "domain": domain,
                "explanation": f"⚠️ {domain} is known for publishing misinformation"
            }
        
        return {
            "score": SOURCE_SCORES["unknown"],
            "category": "unknown",
            "domain": domain,
            "explanation": f"{domain} is not in our verified sources database"
        }
    
    def score_author(self, author: str = None) -> dict:
        """
        Score author credibility.
        
        Note: Full implementation would require a journalist database.
        Currently provides basic analysis.
        
        Args:
            author: Author name
            
        Returns:
            Dictionary with score and analysis
        """
        if not author or author.strip() == "":
            return {
                "score": 0.4,  # Lower for anonymous
                "verified": False,
                "explanation": "No author attribution (anonymous content is less credible)"
            }
        
        author = author.strip()
        
        # Check for suspicious patterns
        suspicious_patterns = [
            "staff",
            "admin",
            "editor",
            "contributor",
            "guest",
            "anonymous"
        ]
        
        if any(pattern in author.lower() for pattern in suspicious_patterns):
            return {
                "score": 0.5,
                "verified": False,
                "author": author,
                "explanation": f"Generic author attribution: {author}"
            }
        
        # Named author = more credible
        return {
            "score": 0.7,
            "verified": False,  # Would need database check for True
            "author": author,
            "explanation": f"Article attributed to: {author}"
        }
    
    def score_combined(
        self, 
        domain: str = None, 
        url: str = None, 
        author: str = None
    ) -> dict:
        """
        Calculate combined source credibility score.
        
        Args:
            domain: Domain name
            url: Full URL
            author: Author name
            
        Returns:
            Combined credibility analysis
        """
        source_result = self.score_source(domain, url)
        author_result = self.score_author(author)
        
        # Weight: 70% source, 30% author
        combined_score = (
            source_result["score"] * 0.7 +
            author_result["score"] * 0.3
        )
        
        return {
            "combined_score": round(combined_score, 3),
            "source": source_result,
            "author": author_result,
            "explanation": self._combine_explanations(source_result, author_result)
        }
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL."""
        try:
            parsed = urlparse(url)
            return parsed.netloc.replace("www.", "")
        except:
            return None
    
    def _is_in_list(self, domain: str, source_list: set) -> bool:
        """Check if domain matches any in the list."""
        for source in source_list:
            if source in domain or domain in source:
                return True
        return False
    
    def _combine_explanations(self, source: dict, author: dict) -> str:
        """Combine explanations into summary."""
        parts = []
        
        if source["category"] == "trusted":
            parts.append("✅ Trusted source")
        elif source["category"] == "misinformation":
            parts.append("⚠️ Known misinformation source")
        else:
            parts.append("❓ Unknown source")
        
        if author.get("author"):
            parts.append(f"by {author['author']}")
        else:
            parts.append("(no author)")
        
        return " ".join(parts)


def score_credibility(domain: str = None, url: str = None, author: str = None) -> dict:
    """Convenience function for credibility scoring."""
    scorer = CredibilityScorer()
    return scorer.score_combined(domain, url, author)

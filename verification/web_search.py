"""
Web Search Verification Module using NewsAPI.
Searches for corroborating articles from trusted sources.
"""

import os
from typing import List, Optional
from datetime import datetime, timedelta

import requests

from config.settings import APIConfig
from config.constants import TRUSTED_SOURCES


class WebSearchVerifier:
    """
    Verifies news claims by searching for corroborating articles.
    
    Uses NewsAPI to find related articles and scores based on:
    - Number of trusted sources reporting the same story
    - Recency of corroborating articles
    """
    
    BASE_URL = "https://newsapi.org/v2/everything"
    
    def __init__(self, api_key: str = None):
        """
        Initialize the verifier.
        
        Args:
            api_key: NewsAPI key (defaults to env variable)
        """
        self.api_key = api_key or APIConfig.NEWSAPI_KEY
        self._available = bool(self.api_key)
    
    def is_available(self) -> bool:
        """Check if API is configured."""
        return self._available
    
    def search(self, query: str, days_back: int = 7) -> dict:
        """
        Search for articles related to a query.
        
        Args:
            query: Search query (key phrases from article)
            days_back: How many days back to search
            
        Returns:
            Dictionary with search results and corroboration score
        """
        if not self._available:
            return {
                "success": False,
                "error": "NewsAPI key not configured",
                "corroboration_score": 0.5,  # Neutral
                "articles": []
            }
        
        try:
            # Calculate date range
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days_back)
            
            # Make API request
            params = {
                "q": query,
                "from": from_date.strftime("%Y-%m-%d"),
                "to": to_date.strftime("%Y-%m-%d"),
                "language": "en",
                "sortBy": "relevancy",
                "pageSize": 20,
                "apiKey": self.api_key
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            
            if response.status_code == 401:
                return {
                    "success": False,
                    "error": "Invalid NewsAPI key",
                    "corroboration_score": 0.5,
                    "articles": []
                }
            
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "ok":
                return {
                    "success": False,
                    "error": data.get("message", "Unknown API error"),
                    "corroboration_score": 0.5,
                    "articles": []
                }
            
            # Process articles
            articles = data.get("articles", [])
            processed = self._process_articles(articles)
            
            # Calculate corroboration score
            score = self._calculate_score(processed)
            
            return {
                "success": True,
                "total_found": data.get("totalResults", 0),
                "articles": processed[:10],  # Return top 10
                "trusted_count": len([a for a in processed if a["is_trusted"]]),
                "corroboration_score": score,
                "explanation": self._get_explanation(processed, score)
            }
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timed out",
                "corroboration_score": 0.5,
                "articles": []
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Request failed: {str(e)}",
                "corroboration_score": 0.5,
                "articles": []
            }
    
    def _process_articles(self, articles: List[dict]) -> List[dict]:
        """Process raw API articles."""
        processed = []
        
        for article in articles:
            source = article.get("source", {})
            source_name = source.get("name", "Unknown")
            
            # Get domain from URL
            url = article.get("url", "")
            domain = self._extract_domain(url)
            
            is_trusted = self._is_trusted_source(domain)
            
            processed.append({
                "title": article.get("title", ""),
                "source": source_name,
                "domain": domain,
                "url": url,
                "published_at": article.get("publishedAt"),
                "description": article.get("description", ""),
                "is_trusted": is_trusted
            })
        
        return processed
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        from urllib.parse import urlparse
        try:
            parsed = urlparse(url)
            return parsed.netloc.replace("www.", "")
        except:
            return ""
    
    def _is_trusted_source(self, domain: str) -> bool:
        """Check if domain is in trusted sources list."""
        domain = domain.lower()
        for trusted in TRUSTED_SOURCES:
            if trusted in domain or domain in trusted:
                return True
        return False
    
    def _calculate_score(self, articles: List[dict]) -> float:
        """
        Calculate corroboration score.
        
        Score based on:
        - Total articles found
        - Trusted sources count
        """
        if not articles:
            return 0.3  # No corroborating articles = suspicious
        
        trusted_count = len([a for a in articles if a["is_trusted"]])
        total = len(articles)
        
        # Base score from total articles
        if total >= 10:
            base_score = 0.7
        elif total >= 5:
            base_score = 0.5
        elif total >= 2:
            base_score = 0.4
        else:
            base_score = 0.3
        
        # Bonus for trusted sources
        trusted_bonus = min(trusted_count * 0.1, 0.3)
        
        return min(base_score + trusted_bonus, 1.0)
    
    def _get_explanation(self, articles: List[dict], score: float) -> str:
        """Generate explanation."""
        total = len(articles)
        trusted = len([a for a in articles if a["is_trusted"]])
        
        if total == 0:
            return "No corroborating articles found. This story may be unverified."
        
        explanation = f"Found {total} related article"
        if total > 1:
            explanation += "s"
        
        if trusted > 0:
            explanation += f", including {trusted} from trusted sources"
            sources = [a["source"] for a in articles if a["is_trusted"]][:3]
            explanation += f" ({', '.join(sources)})"
        
        return explanation


def search_web(query: str, days_back: int = 7) -> dict:
    """Convenience function for web search verification."""
    verifier = WebSearchVerifier()
    return verifier.search(query, days_back)

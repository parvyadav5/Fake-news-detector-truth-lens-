"""
Fact-Checking Module using Google Fact Check Tools API.
Verifies claims against known fact-check database.
"""

import os
from typing import List, Optional
from urllib.parse import quote_plus
from difflib import SequenceMatcher

import requests

from config.settings import APIConfig
from config.constants import FACTCHECK_RATINGS


class FactChecker:
    """
    Verifies claims using Google Fact Check Tools API.
    
    Searches for matching fact-checks and returns:
    - Matching claims
    - Ratings (True/False/etc.)
    - Sources (Snopes, PolitiFact, etc.)
    """
    
    BASE_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    
    def __init__(self, api_key: str = None):
        """
        Initialize the fact checker.
        
        Args:
            api_key: Google API key (defaults to env variable)
        """
        self.api_key = api_key or APIConfig.GOOGLE_FACTCHECK_API_KEY
        self._available = bool(self.api_key)
    
    def is_available(self) -> bool:
        """Check if API is configured."""
        return self._available
    
    def check(self, query: str, max_results: int = 10) -> dict:
        """
        Search for fact-checks related to a claim.
        
        Args:
            query: Claim or key phrases to check
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with fact-check results and score
        """
        if not self._available:
            return {
                "success": False,
                "error": "Google Fact Check API key not configured",
                "fact_check_score": 0.5,  # Neutral
                "claims": []
            }
        
        try:
            # Make API request
            params = {
                "query": query,
                "languageCode": "en",
                "pageSize": max_results,
                "key": self.api_key
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            
            if response.status_code == 400:
                return {
                    "success": False,
                    "error": "Invalid API key or request",
                    "fact_check_score": 0.5,
                    "claims": []
                }
            
            response.raise_for_status()
            data = response.json()
            
            # Process claims with relevance filtering
            claims = data.get("claims", [])
            processed = self._process_claims(claims, original_query=query)
            
            # Calculate score
            score = self._calculate_score(processed)
            
            return {
                "success": True,
                "claims": processed,
                "total_found": len(processed),
                "fact_check_score": score,
                "explanation": self._get_explanation(processed, score)
            }
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timed out",
                "fact_check_score": 0.5,
                "claims": []
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Request failed: {str(e)}",
                "fact_check_score": 0.5,
                "claims": []
            }
    
    def _process_claims(self, claims: List[dict], original_query: str = "") -> List[dict]:
        """
        Process raw API claims with relevance filtering.
        
        Only includes claims that are actually related to the user's query,
        not just any claim that mentions the same entities.
        """
        processed = []
        
        for claim in claims:
            text = claim.get("text", "")
            claimant = claim.get("claimant", "Unknown")
            
            # Calculate relevance to original query
            relevance = self._calculate_relevance(original_query, text)
            
            # Skip claims with low relevance (< 50%)
            # This prevents unrelated fact-checks from affecting the score
            # A claim about "Modi's partymate criticises him" is not the same as
            # "Modi is the PM of India" - we need high similarity to count it
            if relevance < 0.50:
                continue
            
            # Process each review
            reviews = claim.get("claimReview", [])
            for review in reviews:
                publisher = review.get("publisher", {})
                
                rating = review.get("textualRating", "Unknown")
                rating_normalized = self._normalize_rating(rating)
                
                processed.append({
                    "claim_text": text,
                    "claimant": claimant,
                    "rating": rating,
                    "rating_normalized": rating_normalized,
                    "relevance_score": round(relevance, 2),
                    "publisher": publisher.get("name", "Unknown"),
                    "publisher_url": publisher.get("site", ""),
                    "review_url": review.get("url", ""),
                    "review_date": review.get("reviewDate"),
                    "title": review.get("title", "")
                })
        
        return processed
    
    def _calculate_relevance(self, query: str, claim_text: str) -> float:
        """
        Calculate how relevant a fact-check claim is to the original query.
        
        Uses fuzzy string matching to determine if the claim is actually
        about the same topic/statement as what the user submitted.
        """
        if not query or not claim_text:
            return 0.0
        
        # Normalize both texts
        query_lower = query.lower().strip()
        claim_lower = claim_text.lower().strip()
        
        # Use SequenceMatcher for fuzzy matching
        similarity = SequenceMatcher(None, query_lower, claim_lower).ratio()
        
        # Also check for keyword overlap (more lenient)
        query_words = set(query_lower.split())
        claim_words = set(claim_lower.split())
        
        # Remove common words
        stopwords = {'the', 'is', 'a', 'an', 'and', 'or', 'of', 'to', 'in', 'that', 'it', 'for', 'on', 'with', 'as', 'was', 'are', 'be', 'has', 'have', 'from', 'by'}
        query_words = query_words - stopwords
        claim_words = claim_words - stopwords
        
        if not query_words:
            return similarity
        
        # Calculate word overlap
        overlap = len(query_words & claim_words) / len(query_words)
        
        # Combine similarity and overlap (weighted average)
        relevance = (similarity * 0.4) + (overlap * 0.6)
        
        return relevance
    
    def _normalize_rating(self, rating: str) -> float:
        """
        Normalize rating text to a 0-1 score.
        
        1.0 = True
        0.0 = False
        0.5 = Unknown/Mixture
        """
        rating_lower = rating.lower().strip()
        
        # Check against known ratings
        for key, value in FACTCHECK_RATINGS.items():
            if key in rating_lower:
                return value
        
        # Handle common variations
        if any(word in rating_lower for word in ["true", "correct", "accurate", "verified"]):
            return 0.9
        elif any(word in rating_lower for word in ["false", "wrong", "incorrect", "fake", "hoax"]):
            return 0.1
        elif any(word in rating_lower for word in ["misleading", "exaggerated", "distorted"]):
            return 0.3
        elif any(word in rating_lower for word in ["mixed", "partly", "partially", "half"]):
            return 0.5
        
        return 0.5  # Unknown
    
    def _calculate_score(self, claims: List[dict]) -> float:
        """
        Calculate overall fact-check score.
        
        Uses average of normalized ratings, weighted by relevance.
        """
        if not claims:
            return 0.5  # No fact-checks = neutral
        
        # Average of normalized ratings
        ratings = [c["rating_normalized"] for c in claims]
        avg_rating = sum(ratings) / len(ratings)
        
        return round(avg_rating, 3)
    
    def _get_explanation(self, claims: List[dict], score: float) -> str:
        """Generate explanation."""
        if not claims:
            return "No matching fact-checks found for this claim."
        
        count = len(claims)
        explanation = f"Found {count} fact-check"
        if count > 1:
            explanation += "s"
        
        # Summarize ratings
        true_count = len([c for c in claims if c["rating_normalized"] >= 0.7])
        false_count = len([c for c in claims if c["rating_normalized"] <= 0.3])
        
        if true_count > 0 and false_count == 0:
            explanation += f". Rated as TRUE by {true_count} source(s)"
        elif false_count > 0 and true_count == 0:
            explanation += f". Rated as FALSE by {false_count} source(s)"
        elif true_count > 0 and false_count > 0:
            explanation += f". Mixed ratings: {true_count} TRUE, {false_count} FALSE"
        
        # Add sources
        sources = list(set(c["publisher"] for c in claims))[:3]
        explanation += f" ({', '.join(sources)})"
        
        return explanation


def check_facts(query: str) -> dict:
    """Convenience function for fact-checking."""
    checker = FactChecker()
    return checker.check(query)

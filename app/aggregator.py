"""
Credibility Aggregation Engine.
Combines all analysis signals into a final verdict.
"""

from typing import Dict, Any, Optional

from config.settings import ScoringConfig


class AggregationEngine:
    """
    Aggregates all analysis signals into a final credibility score.
    
    Combines:
    - ML prediction
    - Source credibility
    - Web corroboration
    - Fact-check results
    - Freshness
    
    Using configurable weights.
    """
    
    def __init__(self, weights: Dict[str, float] = None):
        """
        Initialize the aggregator.
        
        Args:
            weights: Custom weights (defaults to config)
        """
        self.weights = weights or {
            "ml_score": ScoringConfig.WEIGHT_ML_SCORE,
            "source_credibility": ScoringConfig.WEIGHT_SOURCE_CREDIBILITY,
            "web_corroboration": ScoringConfig.WEIGHT_WEB_CORROBORATION,
            "fact_check": ScoringConfig.WEIGHT_FACT_CHECK,
            "freshness": ScoringConfig.WEIGHT_FRESHNESS,
        }
    
    def aggregate(
        self,
        ml_result: Dict[str, Any],
        source_result: Dict[str, Any],
        web_result: Dict[str, Any],
        factcheck_result: Dict[str, Any],
        freshness_result: Dict[str, Any],
        phrase_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Aggregate all analysis results into final verdict.
        
        Args:
            ml_result: ML prediction results
            source_result: Source credibility results
            web_result: Web search verification results
            factcheck_result: Fact-checking results
            freshness_result: Freshness analysis results
            phrase_result: Suspicious phrase detection results
            
        Returns:
            Aggregated analysis with verdict and scores
        """
        # Extract individual scores
        scores = {
            "ml_score": self._extract_ml_score(ml_result),
            "source_credibility": self._extract_source_score(source_result),
            "web_corroboration": self._extract_web_score(web_result),
            "fact_check_score": self._extract_factcheck_score(factcheck_result),
            "freshness_score": self._extract_freshness_score(freshness_result),
        }
        
        # Adjust weights for short/uncertain ML inputs
        # When ML model is uncertain (45-55% range), reduce its influence
        # and rely more on other signals
        adjusted_weights = self._adjust_weights_for_context(scores, factcheck_result)
        
        # Calculate weighted score with adjusted weights
        weighted_score = self._calculate_weighted_score(scores, adjusted_weights)
        
        # Adjust for suspicious phrases
        phrase_penalty = self._calculate_phrase_penalty(phrase_result)
        adjusted_score = max(0, weighted_score - phrase_penalty)
        
        # Determine verdict
        verdict, confidence = self._determine_verdict(adjusted_score, scores)
        
        # Calculate overall credibility (0-100 scale)
        credibility_score = int(adjusted_score * 100)
        
        return {
            "verdict": verdict,
            "confidence": confidence,
            "credibility_score": credibility_score,
            "weighted_score": round(weighted_score, 3),
            "adjusted_score": round(adjusted_score, 3),
            "phrase_penalty": round(phrase_penalty, 3),
            "sub_scores": {k: round(v, 3) for k, v in scores.items()},
            "weights_used": adjusted_weights
        }
    
    def _adjust_weights_for_context(
        self, 
        scores: Dict[str, float],
        factcheck_result: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Adjust weights based on context (e.g., uncertain ML predictions or ML-only mode).
        
        When ML model is uncertain (45-55%), it may be because:
        - Input is too short (model trained on long articles)
        - Input is not typical news format
        
        In ML-only mode, use 100% ML weight.
        """
        adjusted = dict(self.weights)
        ml_score = scores.get("ml_score", 0.5)
        
        # Check if we're in ML-only mode (web verification was skipped)
        ml_only_mode = factcheck_result.get("skipped", False)
        
        if ml_only_mode:
            # ML-only mode: use 100% ML weight
            return {
                "ml_score": 1.0,
                "source_credibility": 0.0,
                "web_corroboration": 0.0,
                "fact_check": 0.0,
                "freshness": 0.0,
            }
        
        # Check if ML is uncertain (in the 45-55% range)
        ml_is_uncertain = 0.45 <= ml_score <= 0.55
        
        # Check if fact-check found no relevant claims
        factcheck_empty = not factcheck_result.get("claims", [])
        
        if ml_is_uncertain:
            # ML is uncertain - reduce its weight
            adjusted["ml_score"] = 0.15  # Was 0.35
            
            if not factcheck_empty:
                # If we have relevant fact-checks, boost that weight
                adjusted["fact_check"] = 0.35  # Was 0.15
            else:
                # No fact-checks - rely more on web corroboration
                adjusted["web_corroboration"] = 0.35  # Was 0.20
        
        return adjusted
    
    def _extract_ml_score(self, result: Dict) -> float:
        """Extract score from ML result."""
        if not result or result.get("error"):
            return 0.5  # Neutral if unavailable
        
        # Use real_probability as the credibility score
        return result.get("real_probability", 0.5)
    
    def _extract_source_score(self, result: Dict) -> float:
        """Extract score from source credibility result."""
        if not result:
            return 0.5
        return result.get("combined_score", result.get("score", 0.5))
    
    def _extract_web_score(self, result: Dict) -> float:
        """Extract score from web verification result."""
        if not result or not result.get("success"):
            return 0.5
        return result.get("corroboration_score", 0.5)
    
    def _extract_factcheck_score(self, result: Dict) -> float:
        """Extract score from fact-check result."""
        if not result or not result.get("success"):
            return 0.5
        return result.get("fact_check_score", 0.5)
    
    def _extract_freshness_score(self, result: Dict) -> float:
        """Extract score from freshness result."""
        if not result:
            return 0.5
        return result.get("score", 0.5)
    
    def _calculate_weighted_score(
        self, 
        scores: Dict[str, float],
        weights: Dict[str, float] = None
    ) -> float:
        """Calculate weighted average of all scores."""
        use_weights = weights or self.weights
        total_weight = 0
        weighted_sum = 0
        
        for key, weight in use_weights.items():
            score_key = key
            if key == "fact_check":
                score_key = "fact_check_score"
            
            if score_key in scores:
                weighted_sum += scores[score_key] * weight
                total_weight += weight
        
        if total_weight == 0:
            return 0.5
        
        return weighted_sum / total_weight
    
    def _calculate_phrase_penalty(self, phrase_result: Dict) -> float:
        """Calculate credibility penalty from suspicious phrases."""
        if not phrase_result:
            return 0.0
        
        count = phrase_result.get("count", 0)
        
        # Progressive penalty
        if count == 0:
            return 0.0
        elif count <= 2:
            return 0.05
        elif count <= 5:
            return 0.10
        else:
            return 0.15
    
    def _determine_verdict(
        self, 
        score: float, 
        sub_scores: Dict[str, float]
    ) -> tuple:
        """
        Determine final verdict and confidence.
        
        Returns:
            Tuple of (verdict, confidence)
        """
        # Verdict thresholds
        if score >= 0.6:
            verdict = "REAL"
        elif score <= 0.4:
            verdict = "FAKE"
        else:
            verdict = "UNCERTAIN"
        
        # Calculate confidence based on score distance from 0.5
        # and agreement among sub-scores
        distance = abs(score - 0.5) * 2  # 0 to 1 scale
        
        # Check sub-score agreement
        scores_list = list(sub_scores.values())
        if verdict == "REAL":
            agreement = len([s for s in scores_list if s >= 0.5]) / len(scores_list)
        elif verdict == "FAKE":
            agreement = len([s for s in scores_list if s <= 0.5]) / len(scores_list)
        else:
            agreement = 0.5
        
        # Combine distance and agreement
        confidence = (distance * 0.6 + agreement * 0.4)
        confidence = min(max(confidence, 0.1), 0.99)  # Clamp
        
        return verdict, round(confidence, 3)


def aggregate_results(**kwargs) -> Dict[str, Any]:
    """Convenience function for aggregation."""
    engine = AggregationEngine()
    return engine.aggregate(**kwargs)

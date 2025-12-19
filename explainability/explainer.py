"""
Explainability Module for Fake News Detection.
Generates human-readable explanations for verdicts.
"""

from typing import List, Dict, Any


class Explainer:
    """
    Generates human-readable explanations for fake news verdicts.
    
    Combines signals from all analysis components into
    clear, understandable explanations.
    """
    
    def __init__(self):
        """Initialize the explainer."""
        pass
    
    def explain(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive explanation for analysis results.
        
        Args:
            analysis_results: Combined results from all analysis modules
            
        Returns:
            Dictionary with explanation components
        """
        verdict = analysis_results.get("verdict", "UNKNOWN")
        confidence = analysis_results.get("confidence", 0)
        
        # Collect all signals
        signals = self._collect_signals(analysis_results)
        
        # Generate summary
        summary = self._generate_summary(verdict, confidence, signals)
        
        # Generate detailed breakdown
        breakdown = self._generate_breakdown(analysis_results)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(verdict, signals)
        
        return {
            "summary": summary,
            "signals": signals,
            "breakdown": breakdown,
            "recommendations": recommendations,
            "confidence_explanation": self._explain_confidence(confidence)
        }
    
    def _collect_signals(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Collect and categorize all analysis signals."""
        signals = []
        
        # ML Signal
        ml_score = results.get("sub_scores", {}).get("ml_score", 0.5)
        signals.append({
            "name": "ML Analysis",
            "score": ml_score,
            "impact": self._score_to_impact(ml_score),
            "icon": "🤖",
            "description": self._describe_ml_signal(ml_score)
        })
        
        # Source Credibility Signal
        source_score = results.get("sub_scores", {}).get("source_credibility", 0.5)
        signals.append({
            "name": "Source Credibility",
            "score": source_score,
            "impact": self._score_to_impact(source_score),
            "icon": "📰",
            "description": self._describe_source_signal(source_score, results)
        })
        
        # Web Corroboration Signal
        web_score = results.get("sub_scores", {}).get("web_corroboration", 0.5)
        signals.append({
            "name": "Web Corroboration",
            "score": web_score,
            "impact": self._score_to_impact(web_score),
            "icon": "🔍",
            "description": self._describe_web_signal(web_score, results)
        })
        
        # Fact Check Signal
        fact_score = results.get("sub_scores", {}).get("fact_check_score", 0.5)
        signals.append({
            "name": "Fact Checks",
            "score": fact_score,
            "impact": self._score_to_impact(fact_score),
            "icon": "✓",
            "description": self._describe_factcheck_signal(fact_score, results)
        })
        
        # Freshness Signal
        fresh_score = results.get("sub_scores", {}).get("freshness_score", 0.5)
        signals.append({
            "name": "Freshness",
            "score": fresh_score,
            "impact": self._score_to_impact(fresh_score),
            "icon": "📅",
            "description": self._describe_freshness_signal(fresh_score, results)
        })
        
        # Suspicious Phrases Signal
        phrases = results.get("suspicious_phrases", [])
        phrase_impact = "negative" if len(phrases) > 2 else "neutral"
        signals.append({
            "name": "Language Analysis",
            "score": 1.0 - (len(phrases) * 0.1),  # Rough score
            "impact": phrase_impact,
            "icon": "⚠️",
            "description": self._describe_phrase_signal(phrases)
        })
        
        return signals
    
    def _score_to_impact(self, score: float) -> str:
        """Convert score to impact category."""
        if score >= 0.7:
            return "positive"
        elif score <= 0.3:
            return "negative"
        return "neutral"
    
    def _describe_ml_signal(self, score: float) -> str:
        """Describe ML analysis signal."""
        if score >= 0.8:
            return "Machine learning model strongly indicates genuine content"
        elif score >= 0.6:
            return "Machine learning model suggests likely genuine content"
        elif score >= 0.4:
            return "Machine learning model is uncertain"
        elif score >= 0.2:
            return "Machine learning model suggests potentially fake content"
        return "Machine learning model strongly indicates fake content"
    
    def _describe_source_signal(self, score: float, results: Dict) -> str:
        """Describe source credibility signal."""
        source_info = results.get("source_info", {})
        domain = source_info.get("domain", "Unknown source")
        
        if score >= 0.8:
            return f"Published by trusted source: {domain}"
        elif score <= 0.2:
            return f"⚠️ Published by known misinformation source: {domain}"
        return f"Source not in verified database: {domain}"
    
    def _describe_web_signal(self, score: float, results: Dict) -> str:
        """Describe web corroboration signal."""
        web_results = results.get("web_verification", {})
        trusted_count = web_results.get("trusted_count", 0)
        
        if score >= 0.7:
            return f"Story confirmed by {trusted_count} trusted sources"
        elif score >= 0.4:
            return "Some related articles found, limited confirmation"
        return "No corroborating articles found from trusted sources"
    
    def _describe_factcheck_signal(self, score: float, results: Dict) -> str:
        """Describe fact-check signal."""
        fact_results = results.get("fact_checks", [])
        
        if not fact_results:
            return "No matching fact-checks found"
        
        count = len(fact_results)
        if score >= 0.7:
            return f"Rated TRUE by {count} fact-checker(s)"
        elif score <= 0.3:
            return f"⚠️ Rated FALSE by {count} fact-checker(s)"
        return f"Mixed ratings from {count} fact-checker(s)"
    
    def _describe_freshness_signal(self, score: float, results: Dict) -> str:
        """Describe freshness signal."""
        source_info = results.get("source_info", {})
        date = source_info.get("publish_date")
        
        if not date:
            return "Publication date not available"
        
        if score >= 0.8:
            return "Recently published (within last few days)"
        elif score >= 0.5:
            return "Published within the last month"
        return "Article may be outdated"
    
    def _describe_phrase_signal(self, phrases: List) -> str:
        """Describe suspicious phrases signal."""
        count = len(phrases)
        
        if count == 0:
            return "No clickbait or sensational language detected"
        elif count <= 2:
            return f"Minor use of sensational language ({count} phrase(s))"
        return f"⚠️ Heavy use of clickbait language ({count} phrase(s) detected)"
    
    def _generate_summary(
        self, 
        verdict: str, 
        confidence: float, 
        signals: List[Dict]
    ) -> str:
        """Generate overall summary."""
        positive = len([s for s in signals if s["impact"] == "positive"])
        negative = len([s for s in signals if s["impact"] == "negative"])
        
        if verdict == "REAL":
            if confidence >= 0.8:
                return (
                    f"This article appears to be GENUINE with high confidence. "
                    f"{positive} out of {len(signals)} indicators support authenticity."
                )
            return (
                f"This article is likely GENUINE. "
                f"Some uncertainty remains based on available signals."
            )
        else:  # FAKE
            if confidence >= 0.8:
                return (
                    f"⚠️ This article appears to be FAKE with high confidence. "
                    f"{negative} out of {len(signals)} indicators raise concerns."
                )
            return (
                f"⚠️ This article may contain misinformation. "
                f"Multiple signals suggest caution."
            )
    
    def _generate_breakdown(self, results: Dict) -> List[Dict]:
        """Generate detailed breakdown for each component."""
        breakdown = []
        sub_scores = results.get("sub_scores", {})
        
        for key, value in sub_scores.items():
            breakdown.append({
                "component": key.replace("_", " ").title(),
                "score": value,
                "percentage": int(value * 100)
            })
        
        return breakdown
    
    def _generate_recommendations(
        self, 
        verdict: str, 
        signals: List[Dict]
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if verdict == "FAKE":
            recommendations.append("Do not share this article without verification")
            recommendations.append("Check multiple trusted news sources")
            recommendations.append("Look for official statements on this topic")
        else:
            recommendations.append("Verify with additional sources before sharing")
        
        # Add specific recommendations based on signals
        for signal in signals:
            if signal["name"] == "Source Credibility" and signal["impact"] == "negative":
                recommendations.append("Be cautious of this publication's track record")
            if signal["name"] == "Freshness" and signal["score"] < 0.5:
                recommendations.append("Check for more recent updates on this story")
        
        return recommendations[:5]  # Max 5 recommendations
    
    def _explain_confidence(self, confidence: float) -> str:
        """Explain the confidence level."""
        if confidence >= 0.9:
            return "Very high confidence - strong signals across multiple indicators"
        elif confidence >= 0.7:
            return "High confidence - most indicators agree"
        elif confidence >= 0.5:
            return "Moderate confidence - some conflicting signals"
        return "Low confidence - insufficient data or conflicting signals"


def generate_explanation(analysis_results: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function to generate explanation."""
    explainer = Explainer()
    return explainer.explain(analysis_results)

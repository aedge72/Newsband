"""
Sentiment analysis service using OpenAI API.
Includes fallback keyword-based heuristics.
"""

import json
import re
from typing import List, Tuple, Optional

from openai import OpenAI

from models.article import Article, Sentiment
from config.settings import settings


class SentimentService:
    """Analyzes article sentiment using OpenAI or keyword heuristics."""
    
    # Negative keywords for fallback heuristic
    NEGATIVE_KEYWORDS = [
        "crash", "crisis", "collapse", "death", "dead", "killed", "kill",
        "disaster", "catastrophe", "tragedy", "tragic", "war", "attack",
        "shooting", "murder", "fraud", "scandal", "recession", "layoff",
        "layoffs", "bankruptcy", "bankrupt", "fail", "failure", "failed",
        "plunge", "plummet", "drop", "decline", "loss", "losses", "threat",
        "fear", "panic", "chaos", "explosion", "explode", "terror", "terrorist",
        "violence", "violent", "crime", "criminal", "arrest", "arrested",
        "charged", "guilty", "conviction", "prison", "jail", "lawsuit",
        "downturn", "slump", "default", "deficit", "debt", "inflation",
        "unemployment", "jobless", "fire", "fires", "wildfire", "hurricane",
        "earthquake", "flood", "storm", "outbreak", "epidemic", "pandemic",
        "virus", "infection", "contamination", "pollution", "toxic",
    ]
    
    # Positive keywords for fallback heuristic
    POSITIVE_KEYWORDS = [
        "breakthrough", "success", "successful", "win", "wins", "won",
        "victory", "triumph", "achievement", "achieve", "record", "surge",
        "soar", "rally", "gain", "gains", "grow", "growth", "rise", "rising",
        "boost", "boom", "prosper", "prosperity", "profit", "profits",
        "profitable", "recover", "recovery", "improve", "improvement",
        "innovation", "innovative", "discover", "discovery", "cure",
        "solution", "solve", "solved", "hero", "heroic", "save", "saved",
        "rescue", "rescued", "celebrate", "celebration", "award", "awarded",
        "honor", "honored", "praise", "praised", "milestone", "historic",
        "revolutionary", "transform", "partnership", "agreement", "deal",
        "launch", "launched", "unveil", "unveiled", "expansion", "expand",
    ]
    
    def __init__(self):
        self._client: Optional[OpenAI] = None
        self._init_client()
        self._cache: dict = {}  # Simple in-memory cache
    
    def _init_client(self):
        """Initialize OpenAI client if API key is available."""
        api_key = settings.get_openai_key()
        if api_key:
            try:
                self._client = OpenAI(api_key=api_key)
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
                self._client = None
    
    def analyze_sentiment(self, article: Article) -> Tuple[Sentiment, float]:
        """
        Analyze sentiment of an article.
        
        Args:
            article: Article to analyze
        
        Returns:
            Tuple of (Sentiment, confidence score 0-1)
        """
        # Check cache first
        if article.id in self._cache:
            return self._cache[article.id]
        
        # Try OpenAI if enabled and available
        if settings.sentiment_enabled and self._client:
            result = self._analyze_with_openai(article)
            if result:
                self._cache[article.id] = result
                return result
        
        # Fallback to keyword heuristic
        result = self._analyze_with_keywords(article)
        self._cache[article.id] = result
        return result
    
    def _analyze_with_openai(self, article: Article) -> Optional[Tuple[Sentiment, float]]:
        """Analyze sentiment using OpenAI API."""
        try:
            text = f"{article.title}"
            if article.description:
                text += f" {article.description}"
            
            # Truncate to avoid excessive token usage
            text = text[:500]
            
            response = self._client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a sentiment analyzer for news headlines. 
Analyze the sentiment and respond with ONLY a JSON object in this exact format:
{"sentiment": "NEGATIVE" | "NEUTRAL" | "POSITIVE", "confidence": 0.0-1.0}

Guidelines:
- NEGATIVE: Bad news, crises, disasters, losses, threats, violence, economic downturns
- POSITIVE: Good news, achievements, growth, discoveries, solutions, celebrations
- NEUTRAL: Factual reporting without clear positive/negative tone

Respond with ONLY the JSON, no other text."""
                    },
                    {
                        "role": "user",
                        "content": f"Analyze this news: {text}"
                    }
                ],
                temperature=0.1,
                max_tokens=50,
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Parse JSON response
            try:
                result = json.loads(result_text)
                sentiment_str = result.get("sentiment", "NEUTRAL").upper()
                confidence = float(result.get("confidence", 0.7))
                
                sentiment_map = {
                    "NEGATIVE": Sentiment.NEGATIVE,
                    "NEUTRAL": Sentiment.NEUTRAL,
                    "POSITIVE": Sentiment.POSITIVE,
                }
                
                sentiment = sentiment_map.get(sentiment_str, Sentiment.NEUTRAL)
                return (sentiment, min(max(confidence, 0.0), 1.0))
                
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Error parsing OpenAI response: {e}")
                return None
                
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return None
    
    def _analyze_with_keywords(self, article: Article) -> Tuple[Sentiment, float]:
        """Analyze sentiment using keyword matching."""
        text = f"{article.title} {article.description or ''}".lower()
        
        # Count keyword matches
        negative_count = sum(
            1 for kw in self.NEGATIVE_KEYWORDS
            if re.search(r'\b' + re.escape(kw) + r'\b', text)
        )
        positive_count = sum(
            1 for kw in self.POSITIVE_KEYWORDS
            if re.search(r'\b' + re.escape(kw) + r'\b', text)
        )
        
        # Determine sentiment based on counts
        if negative_count > positive_count and negative_count > 0:
            # Confidence based on how many keywords matched
            confidence = min(0.3 + (negative_count * 0.1), 0.8)
            return (Sentiment.NEGATIVE, confidence)
        elif positive_count > negative_count and positive_count > 0:
            confidence = min(0.3 + (positive_count * 0.1), 0.8)
            return (Sentiment.POSITIVE, confidence)
        else:
            return (Sentiment.NEUTRAL, 0.5)
    
    def analyze_batch(self, articles: List[Article]) -> List[Article]:
        """
        Analyze sentiment for a batch of articles.
        Updates articles in-place and returns them.
        
        Args:
            articles: List of articles to analyze
        
        Returns:
            Same list with sentiment fields populated
        """
        for article in articles:
            sentiment, confidence = self.analyze_sentiment(article)
            article.sentiment = sentiment
            article.sentiment_confidence = confidence
        
        return articles
    
    def clear_cache(self):
        """Clear the sentiment cache."""
        self._cache.clear()
    
    def is_openai_available(self) -> bool:
        """Check if OpenAI API is available."""
        return self._client is not None


# Global service instance
sentiment_service = SentimentService()


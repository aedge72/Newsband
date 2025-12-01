"""
Article data model for NewsBand.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional
import hashlib


class Category(Enum):
    """News categories."""
    GLOBAL = "general"
    BUSINESS = "business"
    SCIENCE = "science"
    TECHNOLOGY = "technology"
    HEALTH = "health"
    ENTERTAINMENT = "entertainment"
    SPORTS = "sports"
    MARKETS = "markets"
    POLITICS = "politics"
    OTHER = "other"
    
    @classmethod
    def from_string(cls, value: str) -> "Category":
        """Convert string to Category enum."""
        value_lower = value.lower()
        for cat in cls:
            if cat.value == value_lower or cat.name.lower() == value_lower:
                return cat
        return cls.OTHER
    
    @property
    def display_name(self) -> str:
        """Get human-readable category name."""
        names = {
            Category.GLOBAL: "Global",
            Category.BUSINESS: "Business",
            Category.SCIENCE: "Science",
            Category.TECHNOLOGY: "Tech",
            Category.HEALTH: "Health",
            Category.ENTERTAINMENT: "Entertainment",
            Category.SPORTS: "Sports",
            Category.MARKETS: "Markets",
            Category.POLITICS: "Politics",
            Category.OTHER: "Other",
        }
        return names.get(self, "Other")
    
    @property
    def icon_char(self) -> str:
        """Get Unicode icon for category (fallback if no image)."""
        icons = {
            Category.GLOBAL: "🌍",
            Category.BUSINESS: "📊",
            Category.SCIENCE: "🔬",
            Category.TECHNOLOGY: "💻",
            Category.HEALTH: "🏥",
            Category.ENTERTAINMENT: "🎬",
            Category.SPORTS: "⚽",
            Category.MARKETS: "📈",
            Category.POLITICS: "🏛️",
            Category.OTHER: "📰",
        }
        return icons.get(self, "📰")


class Sentiment(Enum):
    """Sentiment classification."""
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    POSITIVE = "positive"
    
    @property
    def color(self) -> str:
        """Get color for sentiment (hex)."""
        colors = {
            Sentiment.NEGATIVE: "#FF5722",  # Vibrant orange-red
            Sentiment.NEUTRAL: "#9E9E9E",   # Medium grey
            Sentiment.POSITIVE: "#00BCD4",  # Bright cyan-blue
        }
        return colors.get(self, "#9E9E9E")
    
    @property
    def dark_theme_bg(self) -> str:
        """Get darker background color for dark theme."""
        colors = {
            Sentiment.NEGATIVE: "#E65100",  # Bright deep orange
            Sentiment.NEUTRAL: "#546E7A",   # Blue-grey
            Sentiment.POSITIVE: "#0097A7",  # Bright teal
        }
        return colors.get(self, "#546E7A")
    
    @property
    def light_theme_bg(self) -> str:
        """Get lighter background color for light theme."""
        colors = {
            Sentiment.NEGATIVE: "#FFAB91",  # Light coral orange
            Sentiment.NEUTRAL: "#ECEFF1",   # Light grey
            Sentiment.POSITIVE: "#80DEEA",  # Light cyan
        }
        return colors.get(self, "#ECEFF1")


@dataclass
class Article:
    """Represents a news article."""
    
    title: str
    url: str
    source_name: str
    published_at: datetime
    description: Optional[str] = None
    category_raw: Optional[str] = None
    category: Category = Category.OTHER
    sentiment: Sentiment = Sentiment.NEUTRAL
    sentiment_confidence: float = 0.0
    keywords_matched: List[str] = field(default_factory=list)
    _id: Optional[str] = None
    
    def __post_init__(self):
        """Generate ID after initialization."""
        if self._id is None:
            self._id = self._generate_id()
    
    @property
    def id(self) -> str:
        """Get unique article ID."""
        if self._id is None:
            self._id = self._generate_id()
        return self._id
    
    def _generate_id(self) -> str:
        """Generate unique ID from URL."""
        return hashlib.md5(self.url.encode()).hexdigest()
    
    def get_relative_time(self) -> str:
        """Get human-readable relative time."""
        now = datetime.now()
        diff = now - self.published_at
        
        seconds = diff.total_seconds()
        
        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            mins = int(seconds / 60)
            return f"{mins}m ago"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours}h ago"
        else:
            days = int(seconds / 86400)
            return f"{days}d ago"
    
    def get_truncated_title(self, max_length: int = 80) -> str:
        """Get truncated title for display."""
        if len(self.title) <= max_length:
            return self.title
        return self.title[:max_length - 1].rstrip() + "…"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "url": self.url,
            "source_name": self.source_name,
            "published_at": self.published_at.isoformat(),
            "category_raw": self.category_raw,
            "category": self.category.value,
            "sentiment": self.sentiment.value,
            "sentiment_confidence": self.sentiment_confidence,
            "keywords_matched": self.keywords_matched,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Article":
        """Create Article from dictionary."""
        return cls(
            title=data["title"],
            description=data.get("description"),
            url=data["url"],
            source_name=data["source_name"],
            published_at=datetime.fromisoformat(data["published_at"]),
            category_raw=data.get("category_raw"),
            category=Category.from_string(data.get("category", "other")),
            sentiment=Sentiment(data.get("sentiment", "neutral")),
            sentiment_confidence=data.get("sentiment_confidence", 0.0),
            keywords_matched=data.get("keywords_matched", []),
            _id=data.get("id"),
        )


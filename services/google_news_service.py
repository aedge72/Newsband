"""
Google News RSS feed service.
Fetches news from Google News RSS feeds (free, no API key required).
"""

import feedparser
from datetime import datetime
from typing import List, Optional
from urllib.parse import quote

from models.article import Article, Category
from config.settings import settings


class GoogleNewsService:
    """Fetches news from Google News RSS feeds."""
    
    BASE_URL = "https://news.google.com/rss"
    
    # Map our categories to Google News topic IDs
    TOPIC_MAP = {
        "business": "CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB",
        "technology": "CAAqJggKIiBDQkFTRWdvSUwyMHZNRGRqTVhZU0FtVnVHZ0pWVXlnQVAB",
        "science": "CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp0Y1RjU0FtVnVHZ0pWVXlnQVAB",
        "health": "CAAqIQgKIhtDQkFTRGdvSUwyMHZNR3QwTlRFU0FtVnVLQUFQAQ",
        "entertainment": "CAAqJggKIiBDQkFTRWdvSUwyMHZNREpxYW5RU0FtVnVHZ0pWVXlnQVAB",
        "sports": "CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp1ZEdvU0FtVnVHZ0pWVXlnQVAB",
        "general": None,  # Use top stories
    }
    
    def __init__(self):
        pass
    
    def fetch_top_stories(self, limit: int = 20) -> List[Article]:
        """
        Fetch top stories from Google News.
        
        Args:
            limit: Maximum number of articles to return
        
        Returns:
            List of Article objects
        """
        url = f"{self.BASE_URL}?hl=en-US&gl=US&ceid=US:en"
        return self._fetch_feed(url, "general", limit)
    
    def fetch_by_topic(self, topic: str, limit: int = 20) -> List[Article]:
        """
        Fetch news by topic/category.
        
        Args:
            topic: Topic name (business, technology, science, etc.)
            limit: Maximum number of articles to return
        
        Returns:
            List of Article objects
        """
        topic_id = self.TOPIC_MAP.get(topic.lower())
        
        if topic_id:
            url = f"{self.BASE_URL}/topics/{topic_id}?hl=en-US&gl=US&ceid=US:en"
        else:
            # Fall back to top stories
            url = f"{self.BASE_URL}?hl=en-US&gl=US&ceid=US:en"
        
        return self._fetch_feed(url, topic, limit)
    
    def fetch_by_search(self, query: str, limit: int = 20) -> List[Article]:
        """
        Search Google News for articles matching query.
        
        Args:
            query: Search query
            limit: Maximum number of articles to return
        
        Returns:
            List of Article objects
        """
        encoded_query = quote(query)
        url = f"{self.BASE_URL}/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        return self._fetch_feed(url, None, limit)
    
    def fetch_all_categories(self) -> List[Article]:
        """
        Fetch news from all enabled categories.
        
        Returns:
            Combined list of articles from all categories
        """
        all_articles = []
        enabled = settings.categories_enabled
        
        for category in enabled:
            try:
                articles = self.fetch_by_topic(category, limit=10)
                all_articles.extend(articles)
            except Exception as e:
                print(f"Error fetching Google News category {category}: {e}")
                continue
        
        # Also fetch by keywords if configured
        keywords = settings.keywords
        if keywords:
            for keyword in keywords[:3]:  # Limit to 3 keywords to avoid too many requests
                try:
                    articles = self.fetch_by_search(keyword, limit=5)
                    all_articles.extend(articles)
                except Exception as e:
                    print(f"Error searching Google News for {keyword}: {e}")
                    continue
        
        # Sort by published date (newest first)
        all_articles.sort(key=lambda a: a.published_at, reverse=True)
        
        return all_articles
    
    def _fetch_feed(
        self,
        url: str,
        category: Optional[str],
        limit: int,
    ) -> List[Article]:
        """Fetch and parse RSS feed."""
        try:
            feed = feedparser.parse(url)
            
            if feed.bozo and feed.bozo_exception:
                print(f"RSS feed error: {feed.bozo_exception}")
                return []
            
            articles = []
            
            for entry in feed.entries[:limit]:
                try:
                    article = self._parse_entry(entry, category)
                    if article:
                        articles.append(article)
                except Exception as e:
                    print(f"Error parsing RSS entry: {e}")
                    continue
            
            return articles
            
        except Exception as e:
            print(f"Error fetching RSS feed: {e}")
            return []
    
    def _parse_entry(self, entry: dict, category: Optional[str]) -> Optional[Article]:
        """Parse a single RSS entry into an Article."""
        title = entry.get("title", "")
        link = entry.get("link", "")
        
        if not title or not link:
            return None
        
        # Parse published date
        published_parsed = entry.get("published_parsed")
        if published_parsed:
            try:
                published_at = datetime(*published_parsed[:6])
            except (TypeError, ValueError):
                published_at = datetime.now()
        else:
            published_at = datetime.now()
        
        # Extract source from title (Google News format: "Title - Source")
        source_name = "Google News"
        if " - " in title:
            parts = title.rsplit(" - ", 1)
            if len(parts) == 2:
                title = parts[0].strip()
                source_name = parts[1].strip()
        
        # Get description/summary
        description = entry.get("summary", "")
        # Clean up HTML from description
        if description:
            import re
            description = re.sub(r'<[^>]+>', '', description)
            description = description[:300]  # Truncate
        
        # Determine category
        if category:
            article_category = Category.from_string(category)
        else:
            article_category = Category.OTHER
        
        return Article(
            title=title,
            description=description,
            url=link,
            source_name=source_name,
            published_at=published_at,
            category_raw=category,
            category=article_category,
        )


# Global service instance
google_news_service = GoogleNewsService()


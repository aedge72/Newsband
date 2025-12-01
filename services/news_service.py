"""
News fetching service using TheNewsAPI.com.
"""

import httpx
from datetime import datetime
from typing import List, Optional

from models.article import Article, Category
from config.settings import settings


class NewsService:
    """Fetches news from TheNewsAPI.com."""
    
    BASE_URL = "https://api.thenewsapi.com/v1/news"
    
    # Map our categories to TheNewsAPI categories
    CATEGORY_MAP = {
        "business": "business",
        "technology": "tech",
        "science": "science",
        "general": "general",
        "health": "health",
        "entertainment": "entertainment",
        "sports": "sports",
        "politics": "politics",
    }
    
    def __init__(self):
        self._api_key = settings.get_newsapi_key()
        self._client = httpx.Client(timeout=30.0)
    
    def _check_api_key(self) -> bool:
        """Check if API key is configured."""
        return self._api_key is not None
    
    def fetch_top_headlines(
        self,
        category: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        language: str = "en",
        limit: int = 20,
    ) -> List[Article]:
        """
        Fetch top headlines from TheNewsAPI.
        
        Args:
            category: News category (business, tech, science, general, etc.)
            keywords: Optional list of keywords to search for
            language: Language code (default: en)
            limit: Number of results (max 50 for free tier)
        
        Returns:
            List of Article objects
        """
        if not self._check_api_key():
            print("Warning: TheNewsAPI key not configured")
            return []
        
        try:
            params = {
                "api_token": self._api_key,
                "language": language,  # Removed locale to get articles from all countries
                "limit": min(limit, 50),
            }
            
            if category and category in self.CATEGORY_MAP:
                params["categories"] = self.CATEGORY_MAP[category]
            
            if keywords:
                # Join keywords with comma for search
                params["search"] = ",".join(keywords)
            
            response = self._client.get(
                f"{self.BASE_URL}/top",
                params=params,
            )
            response.raise_for_status()
            
            data = response.json()
            
            # TheNewsAPI returns data in a 'data' array
            articles_data = data.get("data", [])
            
            if not articles_data:
                # Check for error message
                if "error" in data:
                    print(f"TheNewsAPI error: {data.get('error', {}).get('message', 'Unknown error')}")
                return []
            
            return self._parse_articles(articles_data, category)
            
        except httpx.HTTPStatusError as e:
            print(f"HTTP error fetching news: {e}")
            return []
        except httpx.RequestError as e:
            print(f"Request error fetching news: {e}")
            return []
        except Exception as e:
            print(f"Unexpected error fetching news: {e}")
            return []
    
    def fetch_all_categories(self) -> List[Article]:
        """
        Fetch news from all enabled categories.
        
        Returns:
            Combined list of articles from all categories
        """
        all_articles = []
        enabled = settings.categories_enabled
        keywords = settings.keywords
        
        for category in enabled:
            articles = self.fetch_top_headlines(
                category=category,
                keywords=keywords if keywords else None,
                limit=20,  # Increased from 10 to fetch more articles per category
            )
            all_articles.extend(articles)
        
        # Sort by published date (newest first)
        all_articles.sort(key=lambda a: a.published_at, reverse=True)
        
        return all_articles
    
    def _parse_articles(
        self,
        raw_articles: List[dict],
        category: Optional[str] = None,
    ) -> List[Article]:
        """Parse raw API response into Article objects."""
        articles = []
        
        for raw in raw_articles:
            try:
                # Skip articles without required fields
                if not raw.get("title") or not raw.get("url"):
                    continue
                
                # Parse published date
                published_str = raw.get("published_at", "")
                try:
                    # TheNewsAPI format: "2024-01-15T10:30:00.000000Z"
                    published_at = datetime.fromisoformat(
                        published_str.replace("Z", "+00:00").replace(".000000", "")
                    ).replace(tzinfo=None)
                except ValueError:
                    published_at = datetime.now()
                
                # Determine category - TheNewsAPI may return categories as a list
                raw_categories = raw.get("categories", [])
                if isinstance(raw_categories, list) and raw_categories:
                    article_category = Category.from_string(raw_categories[0])
                elif category:
                    article_category = Category.from_string(category)
                else:
                    article_category = Category.OTHER
                
                article = Article(
                    title=raw["title"],
                    description=raw.get("description") or raw.get("snippet"),
                    url=raw["url"],
                    source_name=raw.get("source", "Unknown"),
                    published_at=published_at,
                    category_raw=category,
                    category=article_category,
                )
                
                articles.append(article)
                
            except Exception as e:
                print(f"Error parsing article: {e}")
                continue
        
        return articles
    
    def search_news(
        self,
        query: str,
        limit: int = 20,
    ) -> List[Article]:
        """
        Search for news articles by query.
        
        Args:
            query: Search query
            limit: Number of results
        
        Returns:
            List of matching articles
        """
        if not self._check_api_key():
            print("Warning: TheNewsAPI key not configured")
            return []
        
        try:
            params = {
                "api_token": self._api_key,
                "search": query,
                "limit": min(limit, 50),
                "language": "en",
            }
            
            response = self._client.get(
                f"{self.BASE_URL}/all",
                params=params,
            )
            response.raise_for_status()
            
            data = response.json()
            articles_data = data.get("data", [])
            
            return self._parse_articles(articles_data)
            
        except httpx.HTTPStatusError as e:
            print(f"HTTP error searching news: {e}")
            return []
        except httpx.RequestError as e:
            print(f"Request error searching news: {e}")
            return []
        except Exception as e:
            print(f"Unexpected error searching news: {e}")
            return []
    
    def close(self):
        """Close the HTTP client."""
        self._client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


# Global service instance
news_service = NewsService()

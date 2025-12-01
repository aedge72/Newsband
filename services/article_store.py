"""
Article storage and deduplication for NewsBand.
Maintains a local cache of recent articles to avoid re-showing.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set

from models.article import Article
from config.settings import settings


class ArticleStore:
    """Manages local article cache with deduplication."""
    
    MAX_ARTICLES = 200  # Maximum articles to keep in cache
    
    def __init__(self):
        self._articles: Dict[str, Article] = {}  # id -> Article
        self._shown_ids: Set[str] = set()  # IDs that have been shown
        self._cache_file = settings.get_cache_dir() / "articles.json"
        self._shown_file = settings.get_cache_dir() / "shown.json"
        self.load()
    
    def load(self):
        """Load cached articles from disk."""
        # Load articles
        if self._cache_file.exists():
            try:
                with open(self._cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for article_data in data:
                        try:
                            article = Article.from_dict(article_data)
                            self._articles[article.id] = article
                        except (KeyError, ValueError) as e:
                            print(f"Warning: Skipping invalid article: {e}")
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load article cache: {e}")
        
        # Load shown IDs
        if self._shown_file.exists():
            try:
                with open(self._shown_file, 'r', encoding='utf-8') as f:
                    self._shown_ids = set(json.load(f))
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load shown IDs: {e}")
    
    def save(self):
        """Save cached articles to disk."""
        try:
            # Save articles
            articles_data = [a.to_dict() for a in self._articles.values()]
            with open(self._cache_file, 'w', encoding='utf-8') as f:
                json.dump(articles_data, f, indent=2)
            
            # Save shown IDs (only keep recent ones)
            recent_shown = list(self._shown_ids)[-self.MAX_ARTICLES:]
            with open(self._shown_file, 'w', encoding='utf-8') as f:
                json.dump(recent_shown, f)
                
        except IOError as e:
            print(f"Warning: Could not save cache: {e}")
    
    def add_articles(self, articles: List[Article]) -> List[Article]:
        """
        Add articles to cache and return only new ones.
        Performs deduplication based on article ID (URL hash).
        """
        new_articles = []
        
        for article in articles:
            if article.id not in self._articles:
                self._articles[article.id] = article
                new_articles.append(article)
        
        # Trim cache if too large
        self._trim_cache()
        self.save()
        
        return new_articles
    
    def _trim_cache(self):
        """Remove oldest articles if cache exceeds max size."""
        if len(self._articles) > self.MAX_ARTICLES:
            # Sort by published_at and keep most recent
            sorted_articles = sorted(
                self._articles.values(),
                key=lambda a: a.published_at,
                reverse=True
            )
            self._articles = {a.id: a for a in sorted_articles[:self.MAX_ARTICLES]}
    
    def get_unshown_articles(self) -> List[Article]:
        """Get articles that haven't been shown yet."""
        return [
            article for article in self._articles.values()
            if article.id not in self._shown_ids
        ]
    
    def get_all_articles(self) -> List[Article]:
        """Get all cached articles, sorted by date (newest first)."""
        return sorted(
            self._articles.values(),
            key=lambda a: a.published_at,
            reverse=True
        )
    
    def mark_as_shown(self, article_id: str):
        """Mark an article as shown."""
        self._shown_ids.add(article_id)
        self.save()
    
    def is_shown(self, article_id: str) -> bool:
        """Check if an article has been shown."""
        return article_id in self._shown_ids
    
    def is_duplicate(self, article: Article) -> bool:
        """Check if an article is already in the cache."""
        return article.id in self._articles
    
    def get_article(self, article_id: str) -> Optional[Article]:
        """Get a specific article by ID."""
        return self._articles.get(article_id)
    
    def update_article(self, article: Article):
        """Update an existing article (e.g., after sentiment analysis)."""
        if article.id in self._articles:
            self._articles[article.id] = article
            self.save()
    
    def clear_shown(self):
        """Clear the shown history (allows re-showing articles)."""
        self._shown_ids.clear()
        self.save()
    
    def clear_all(self):
        """Clear all cached articles."""
        self._articles.clear()
        self._shown_ids.clear()
        self.save()
    
    def get_stats(self) -> dict:
        """Get cache statistics."""
        return {
            "total_articles": len(self._articles),
            "shown_articles": len(self._shown_ids),
            "unshown_articles": len(self.get_unshown_articles()),
        }


# Global store instance
article_store = ArticleStore()


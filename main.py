"""
NewsBand - Desktop News Banner Application
Main entry point that wires all components together.
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Optional

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import settings
from services.news_service import news_service
from services.google_news_service import google_news_service
from services.sentiment_service import sentiment_service
from services.article_store import article_store
from ui.banner import NewsBanner
from ui.settings_window import SettingsWindow
from ui.articles_list_window import ArticlesListWindow
from ui.tray_icon import TrayIcon


class NewsBandApp:
    """Main application controller."""
    
    def __init__(self):
        self._banner: Optional[NewsBanner] = None
        self._tray: Optional[TrayIcon] = None
        self._settings_window: Optional[SettingsWindow] = None
        self._articles_window: Optional[ArticlesListWindow] = None
        self._is_running = False
        self._refresh_job = None
    
    def run(self):
        """Start the application."""
        print("Starting NewsBand...")
        
        # Check for API keys
        if not settings.get_newsapi_key():
            print("Warning: NewsAPI key not configured. Edit .env file to add your API key.")
        if not settings.get_openai_key():
            print("Warning: OpenAI API key not configured. Falling back to keyword-based sentiment.")
        
        # Create banner
        self._banner = NewsBanner(
            on_settings_click=self._show_settings,
            on_quit=self._quit,
            on_view_all=self._show_all_articles,
        )
        
        # Create tray icon
        self._tray = TrayIcon(
            on_show_hide=self._toggle_banner,
            on_settings=self._show_settings,
            on_quit=self._quit,
            on_pause=self._pause,
            on_resume=self._resume,
        )
        
        # Check for paused state from previous session
        self._check_pause_state()
        
        # Start tray icon
        self._tray.start()
        
        # Schedule initial fetch
        self._banner.schedule(1000, self._fetch_and_display)
        
        # Schedule periodic refresh
        self._schedule_refresh()
        
        # Run the main loop
        self._is_running = True
        print("NewsBand is running. Right-click the banner or tray icon for options.")
        self._banner.run()
    
    def _check_pause_state(self):
        """Check if app was paused and if pause has expired."""
        if settings.is_paused and settings.pause_until:
            try:
                pause_until = datetime.fromisoformat(settings.pause_until)
                if datetime.now() >= pause_until:
                    # Pause has expired, resume
                    settings.is_paused = False
                    settings.pause_until = None
            except ValueError:
                settings.is_paused = False
                settings.pause_until = None
    
    def _fetch_and_display(self):
        """Fetch news and display in banner."""
        if settings.is_paused:
            return
        
        try:
            print("Fetching news...")
            
            # Fetch from TheNewsAPI
            articles = news_service.fetch_all_categories()
            print(f"TheNewsAPI: {len(articles)} articles")
            
            # Fetch from Google News RSS (free, unlimited)
            try:
                google_articles = google_news_service.fetch_all_categories()
                print(f"Google News: {len(google_articles)} articles")
                articles.extend(google_articles)
            except Exception as e:
                print(f"Google News fetch error: {e}")
            
            if not articles:
                print("No articles fetched. Check your API key and internet connection.")
                self._banner._show_error("Unable to fetch news")
                return
            
            print(f"Total fetched: {len(articles)} articles")
            
            # Add to store (deduplication)
            new_articles = article_store.add_articles(articles)
            print(f"Added {len(new_articles)} new articles to cache")
            
            # Clear shown list if we have new articles (allows re-rotation)
            if new_articles:
                article_store.clear_shown()
            
            # Analyze sentiment
            if new_articles:
                print("Analyzing sentiment...")
                sentiment_service.analyze_batch(new_articles)
                
                # Update articles in store with sentiment
                for article in new_articles:
                    article_store.update_article(article)
            
            # Get articles to display (prioritize new/unshown)
            display_articles = article_store.get_unshown_articles()
            if not display_articles:
                # Fall back to all articles if all have been shown
                display_articles = article_store.get_all_articles()
            
            # Limit to recent articles
            display_articles = display_articles[:50]
            
            if display_articles:
                self._banner.set_articles(display_articles)
                print(f"Displaying {len(display_articles)} articles")
            else:
                self._banner._show_no_articles()
                
        except Exception as e:
            print(f"Error fetching news: {e}")
            self._banner._show_error("Error fetching news")
    
    def _schedule_refresh(self):
        """Schedule the next news refresh."""
        if self._refresh_job:
            self._banner.root.after_cancel(self._refresh_job)
        
        interval_ms = settings.refresh_interval_minutes * 60 * 1000
        self._refresh_job = self._banner.schedule(interval_ms, self._do_refresh)
    
    def _do_refresh(self):
        """Perform refresh and reschedule."""
        self._fetch_and_display()
        self._schedule_refresh()
    
    def _toggle_banner(self):
        """Toggle banner visibility."""
        if self._tray.is_visible:
            self._banner.show()
        else:
            self._banner.hide()
    
    def _show_settings(self):
        """Show settings window."""
        if self._settings_window is None:
            self._settings_window = SettingsWindow(
                parent=self._banner.root,
                on_save=self._on_settings_saved,
            )
        self._settings_window.show()
    
    def _show_all_articles(self):
        """Show all articles window."""
        if self._articles_window is None:
            self._articles_window = ArticlesListWindow(
                parent=self._banner.root,
                get_articles=article_store.get_all_articles,
            )
        self._articles_window.show()
    
    def _on_settings_saved(self):
        """Handle settings saved."""
        print("Settings saved, refreshing...")
        self._banner.refresh_appearance()
        self._schedule_refresh()
        # Clear shown articles to allow re-showing with new filters
        article_store.clear_shown()
        self._fetch_and_display()
    
    def _pause(self, minutes: int):
        """Pause the banner."""
        settings.is_paused = True
        settings.pause_until = (datetime.now() + timedelta(minutes=minutes)).isoformat()
        self._banner._show_paused_message(minutes)
        
        # Schedule resume
        self._banner.schedule(minutes * 60 * 1000, self._check_auto_resume)
    
    def _check_auto_resume(self):
        """Check if pause has expired and auto-resume."""
        self._check_pause_state()
        if not settings.is_paused:
            self._resume()
    
    def _resume(self):
        """Resume from pause."""
        settings.is_paused = False
        settings.pause_until = None
        self._fetch_and_display()
    
    def _quit(self):
        """Quit the application."""
        print("Shutting down NewsBand...")
        self._is_running = False
        
        if self._tray:
            self._tray.stop()
        
        if self._banner:
            self._banner.quit()
        
        # Close services
        news_service.close()
        
        print("Goodbye!")


def main():
    """Main entry point."""
    try:
        app = NewsBandApp()
        app.run()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()


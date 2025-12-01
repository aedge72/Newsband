"""
News banner UI component.
Always-on-top window displaying rotating headlines.
"""

import tkinter as tk
from tkinter import font as tkfont
import webbrowser
from typing import List, Optional, Callable
from datetime import datetime

from models.article import Article, Sentiment
from config.settings import settings


class NewsBanner:
    """Always-on-top news banner window."""
    
    # Size configurations
    SIZES = {
        "small": {"height": 35, "font_size": 10, "icon_size": 14},
        "medium": {"height": 50, "font_size": 12, "icon_size": 18},
        "large": {"height": 65, "font_size": 14, "icon_size": 22},
    }
    
    # Theme configurations
    THEMES = {
        "dark": {
            "bg": "#1a1a2e",
            "fg": "#eaeaea",
            "source_fg": "#888888",
            "border": "#333355",
        },
        "light": {
            "bg": "#f5f5f5",
            "fg": "#222222",
            "source_fg": "#666666",
            "border": "#cccccc",
        },
    }
    
    def __init__(
        self,
        on_settings_click: Optional[Callable] = None,
        on_quit: Optional[Callable] = None,
        on_view_all: Optional[Callable] = None,
    ):
        self._articles: List[Article] = []
        self._current_index = 0
        self._is_paused = False
        self._is_hovering = False
        self._rotation_job = None
        self._on_settings_click = on_settings_click
        self._on_quit = on_quit
        self._on_view_all = on_view_all
        
        # Create window
        self._root = tk.Tk()
        self._root.title("NewsBand")
        self._root.overrideredirect(True)  # Remove window decorations
        self._root.attributes("-topmost", True)  # Always on top
        self._root.attributes("-alpha", 0.95)  # Slight transparency
        
        # Prevent window from appearing in taskbar (Windows)
        try:
            self._root.attributes("-toolwindow", True)
        except tk.TclError:
            pass  # Not available on all platforms
        
        # Configure appearance
        self._configure_window()
        self._create_widgets()
        self._setup_bindings()
        self._position_window()
        
        # Start with placeholder
        self._show_placeholder()
    
    def _configure_window(self):
        """Configure window size and appearance."""
        size_config = self.SIZES.get(settings.banner_size, self.SIZES["medium"])
        theme = self.THEMES.get(settings.theme, self.THEMES["dark"])
        
        self._height = size_config["height"]
        self._font_size = size_config["font_size"]
        self._icon_size = size_config["icon_size"]
        self._theme = theme
        
        # Get screen dimensions
        screen_width = self._root.winfo_screenwidth()
        
        self._root.configure(bg=theme["bg"])
        self._root.geometry(f"{screen_width}x{self._height}")
    
    def _position_window(self):
        """Position window at top or bottom of screen."""
        screen_width = self._root.winfo_screenwidth()
        screen_height = self._root.winfo_screenheight()
        
        if settings.banner_position == "top":
            y = 0
        else:
            # Bottom - account for taskbar (approximately 40px)
            y = screen_height - self._height - 40
        
        self._root.geometry(f"{screen_width}x{self._height}+0+{y}")
    
    def _create_widgets(self):
        """Create the banner widgets."""
        theme = self._theme
        
        # Main container frame
        self._container = tk.Frame(
            self._root,
            bg=theme["bg"],
            highlightbackground=theme["border"],
            highlightthickness=1,
        )
        self._container.pack(fill=tk.BOTH, expand=True)
        
        # Sentiment color bar (left side)
        self._sentiment_bar = tk.Frame(
            self._container,
            width=18,
            bg=Sentiment.NEUTRAL.color,
        )
        self._sentiment_bar.pack(side=tk.LEFT, fill=tk.Y)
        self._sentiment_bar.pack_propagate(False)
        
        # Category icon label
        icon_font = tkfont.Font(size=self._icon_size)
        self._icon_label = tk.Label(
            self._container,
            text="📰",
            font=icon_font,
            bg=theme["bg"],
            fg=theme["fg"],
            padx=8,
        )
        self._icon_label.pack(side=tk.LEFT)
        
        # Content frame (source + headline)
        content_frame = tk.Frame(self._container, bg=theme["bg"])
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 10))
        
        # Source and time label
        source_font = tkfont.Font(size=self._font_size - 2)
        self._source_label = tk.Label(
            content_frame,
            text="",
            font=source_font,
            bg=theme["bg"],
            fg=theme["source_fg"],
            anchor="w",
        )
        self._source_label.pack(side=tk.TOP, fill=tk.X, pady=(2, 0))
        
        # Headline label
        headline_font = tkfont.Font(size=self._font_size, weight="bold")
        self._headline_label = tk.Label(
            content_frame,
            text="Loading news...",
            font=headline_font,
            bg=theme["bg"],
            fg=theme["fg"],
            anchor="w",
            cursor="hand2",
        )
        self._headline_label.pack(side=tk.TOP, fill=tk.X, pady=(0, 2))
        
        # Navigation buttons (right side)
        nav_frame = tk.Frame(self._container, bg=theme["bg"])
        nav_frame.pack(side=tk.RIGHT, padx=10)
        
        btn_font = tkfont.Font(size=self._font_size)
        
        self._prev_btn = tk.Label(
            nav_frame,
            text="◀",
            font=btn_font,
            bg=theme["bg"],
            fg=theme["source_fg"],
            cursor="hand2",
            padx=5,
        )
        self._prev_btn.pack(side=tk.LEFT)
        
        self._counter_label = tk.Label(
            nav_frame,
            text="0/0",
            font=tkfont.Font(size=self._font_size - 2),
            bg=theme["bg"],
            fg=theme["source_fg"],
            padx=5,
        )
        self._counter_label.pack(side=tk.LEFT)
        
        self._next_btn = tk.Label(
            nav_frame,
            text="▶",
            font=btn_font,
            bg=theme["bg"],
            fg=theme["source_fg"],
            cursor="hand2",
            padx=5,
        )
        self._next_btn.pack(side=tk.LEFT)
    
    def _setup_bindings(self):
        """Set up event bindings."""
        # Click on headline opens article
        self._headline_label.bind("<Button-1>", self._on_headline_click)
        self._source_label.bind("<Button-1>", self._on_headline_click)
        
        # Navigation buttons
        self._prev_btn.bind("<Button-1>", lambda e: self._show_previous())
        self._next_btn.bind("<Button-1>", lambda e: self._show_next())
        
        # Hover effects for buttons
        for btn in [self._prev_btn, self._next_btn]:
            btn.bind("<Enter>", lambda e, b=btn: b.configure(fg=self._theme["fg"]))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(fg=self._theme["source_fg"]))
        
        # Pause rotation on hover
        self._container.bind("<Enter>", self._on_hover_enter)
        self._container.bind("<Leave>", self._on_hover_leave)
        for widget in [self._headline_label, self._source_label, self._icon_label]:
            widget.bind("<Enter>", self._on_hover_enter)
            widget.bind("<Leave>", self._on_hover_leave)
        
        # Right-click context menu
        self._root.bind("<Button-3>", self._show_context_menu)
        
        # Create context menu
        self._context_menu = tk.Menu(self._root, tearoff=0)
        self._context_menu.add_command(label="📋 View All Articles", command=self._view_all_articles)
        self._context_menu.add_separator()
        self._context_menu.add_command(label="⏸️ Pause 30 min", command=lambda: self._pause_for(30))
        self._context_menu.add_command(label="⏸️ Pause 1 hour", command=lambda: self._pause_for(60))
        self._context_menu.add_command(label="▶️ Resume", command=self._resume)
        self._context_menu.add_separator()
        self._context_menu.add_command(label="⚙️ Settings", command=self._open_settings)
        self._context_menu.add_separator()
        self._context_menu.add_command(label="❌ Quit", command=self._quit)
    
    def _on_headline_click(self, event):
        """Handle click on headline - open article in browser."""
        if self._articles and 0 <= self._current_index < len(self._articles):
            article = self._articles[self._current_index]
            webbrowser.open(article.url)
    
    def _on_hover_enter(self, event):
        """Pause rotation when hovering."""
        self._is_hovering = True
        # Show tooltip with description
        if self._articles and 0 <= self._current_index < len(self._articles):
            article = self._articles[self._current_index]
            if article.description:
                self._show_tooltip(article.description[:200] + ("..." if len(article.description) > 200 else ""))
    
    def _on_hover_leave(self, event):
        """Resume rotation when hover ends."""
        self._is_hovering = False
        self._hide_tooltip()
    
    def _show_tooltip(self, text: str):
        """Show tooltip with article description."""
        if hasattr(self, '_tooltip') and self._tooltip:
            self._tooltip.destroy()
        
        self._tooltip = tk.Toplevel(self._root)
        self._tooltip.overrideredirect(True)
        self._tooltip.attributes("-topmost", True)
        
        # Position above or below the banner
        x = self._root.winfo_pointerx()
        if settings.banner_position == "bottom":
            y = self._root.winfo_y() - 60
        else:
            y = self._root.winfo_y() + self._height + 5
        
        self._tooltip.geometry(f"+{x}+{y}")
        
        label = tk.Label(
            self._tooltip,
            text=text,
            wraplength=400,
            justify=tk.LEFT,
            bg="#333333",
            fg="#ffffff",
            padx=10,
            pady=5,
            relief=tk.SOLID,
            borderwidth=1,
        )
        label.pack()
    
    def _hide_tooltip(self):
        """Hide the tooltip."""
        if hasattr(self, '_tooltip') and self._tooltip:
            self._tooltip.destroy()
            self._tooltip = None
    
    def _show_context_menu(self, event):
        """Show the right-click context menu."""
        try:
            self._context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._context_menu.grab_release()
    
    def _pause_for(self, minutes: int):
        """Pause the banner for specified minutes."""
        self._is_paused = True
        settings.is_paused = True
        from datetime import timedelta
        pause_until = datetime.now() + timedelta(minutes=minutes)
        settings.pause_until = pause_until.isoformat()
        self._show_paused_message(minutes)
    
    def _resume(self):
        """Resume the banner."""
        self._is_paused = False
        settings.is_paused = False
        settings.pause_until = None
        self._update_display()
    
    def _show_paused_message(self, minutes: int):
        """Show paused message in banner."""
        self._headline_label.configure(text=f"⏸️ Paused for {minutes} minutes")
        self._source_label.configure(text="Right-click and select Resume to continue")
        self._sentiment_bar.configure(bg=self._theme["border"])
    
    def _open_settings(self):
        """Open settings window."""
        if self._on_settings_click:
            self._on_settings_click()
    
    def _view_all_articles(self):
        """Open view all articles window."""
        if self._on_view_all:
            self._on_view_all()
    
    def _quit(self):
        """Quit the application."""
        if self._on_quit:
            self._on_quit()
        else:
            self._root.quit()
    
    def _show_placeholder(self):
        """Show placeholder when no articles available."""
        self._headline_label.configure(text="Loading news...")
        self._source_label.configure(text="Fetching headlines...")
        self._sentiment_bar.configure(bg=self._theme["border"])
        self._counter_label.configure(text="0/0")
    
    def _show_no_articles(self):
        """Show message when no articles are available."""
        self._headline_label.configure(text="No news articles available")
        self._source_label.configure(text="Check your settings or try again later")
        self._sentiment_bar.configure(bg=self._theme["border"])
        self._counter_label.configure(text="0/0")
    
    def _show_error(self, message: str):
        """Show error message in banner."""
        self._headline_label.configure(text=f"⚠️ {message}")
        self._source_label.configure(text="Will retry on next refresh")
        self._sentiment_bar.configure(bg="#E74C3C")  # Red for error
        self._counter_label.configure(text="0/0")
    
    def set_articles(self, articles: List[Article]):
        """Set the articles to display."""
        # Filter out negative if setting is enabled
        if settings.hide_negative:
            articles = [a for a in articles if a.sentiment != Sentiment.NEGATIVE]
        
        self._articles = articles
        self._current_index = 0
        
        if articles:
            self._update_display()
            self._start_rotation()
        else:
            self._show_no_articles()
    
    def add_articles(self, articles: List[Article]):
        """Add new articles to the display queue."""
        if settings.hide_negative:
            articles = [a for a in articles if a.sentiment != Sentiment.NEGATIVE]
        
        # Add new articles at the beginning
        self._articles = articles + self._articles
        
        # Limit total articles
        self._articles = self._articles[:100]
        
        if self._articles and self._current_index == 0:
            self._update_display()
    
    def _update_display(self):
        """Update the display with current article."""
        if self._is_paused:
            return
        
        if not self._articles:
            self._show_no_articles()
            return
        
        if self._current_index >= len(self._articles):
            self._current_index = 0
        
        article = self._articles[self._current_index]
        
        # Update sentiment bar color
        if settings.theme == "dark":
            self._sentiment_bar.configure(bg=article.sentiment.dark_theme_bg)
        else:
            self._sentiment_bar.configure(bg=article.sentiment.color)
        
        # Update icon
        self._icon_label.configure(text=article.category.icon_char)
        
        # Update source and time
        self._source_label.configure(
            text=f"{article.source_name} · {article.get_relative_time()}"
        )
        
        # Update headline
        self._headline_label.configure(text=article.get_truncated_title(100))
        
        # Update counter
        self._counter_label.configure(
            text=f"{self._current_index + 1}/{len(self._articles)}"
        )
    
    def _show_next(self):
        """Show next article."""
        if self._articles:
            self._current_index = (self._current_index + 1) % len(self._articles)
            self._update_display()
    
    def _show_previous(self):
        """Show previous article."""
        if self._articles:
            self._current_index = (self._current_index - 1) % len(self._articles)
            self._update_display()
    
    def _start_rotation(self):
        """Start automatic rotation of articles."""
        self._stop_rotation()
        self._rotate()
    
    def _stop_rotation(self):
        """Stop automatic rotation."""
        if self._rotation_job:
            self._root.after_cancel(self._rotation_job)
            self._rotation_job = None
    
    def _rotate(self):
        """Rotate to next article."""
        if not self._is_paused and not self._is_hovering and self._articles:
            self._show_next()
        
        # Schedule next rotation
        interval_ms = settings.rotation_interval_seconds * 1000
        self._rotation_job = self._root.after(interval_ms, self._rotate)
    
    def refresh_appearance(self):
        """Refresh appearance after settings change."""
        self._configure_window()
        self._position_window()
        
        # Update theme colors
        theme = self._theme
        self._container.configure(bg=theme["bg"], highlightbackground=theme["border"])
        self._icon_label.configure(bg=theme["bg"], fg=theme["fg"])
        self._source_label.configure(bg=theme["bg"], fg=theme["source_fg"])
        self._headline_label.configure(bg=theme["bg"], fg=theme["fg"])
        self._prev_btn.configure(bg=theme["bg"], fg=theme["source_fg"])
        self._next_btn.configure(bg=theme["bg"], fg=theme["source_fg"])
        self._counter_label.configure(bg=theme["bg"], fg=theme["source_fg"])
        
        self._update_display()
    
    def show(self):
        """Show the banner window."""
        self._root.deiconify()
    
    def hide(self):
        """Hide the banner window."""
        self._root.withdraw()
    
    def run(self):
        """Start the banner main loop."""
        self._root.mainloop()
    
    def quit(self):
        """Quit the banner."""
        self._stop_rotation()
        self._hide_tooltip()
        self._root.quit()
        self._root.destroy()
    
    def schedule(self, delay_ms: int, callback: Callable):
        """Schedule a callback to run after delay."""
        self._root.after(delay_ms, callback)
    
    @property
    def root(self) -> tk.Tk:
        """Get the root Tk window."""
        return self._root


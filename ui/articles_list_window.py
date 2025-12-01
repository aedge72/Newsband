"""
Articles list window for NewsBand.
Displays all cached articles in a scrollable list.
"""

import tkinter as tk
from tkinter import ttk
import webbrowser
from typing import List, Optional, Callable

from models.article import Article, Sentiment
from config.settings import settings


class ArticlesListWindow:
    """Window displaying all cached articles."""
    
    def __init__(
        self,
        parent: Optional[tk.Tk] = None,
        get_articles: Optional[Callable[[], List[Article]]] = None,
    ):
        self._parent = parent
        self._get_articles = get_articles
        self._window: Optional[tk.Toplevel] = None
        self._articles: List[Article] = []
        self._filtered_articles: List[Article] = []
        self._filter_var: Optional[tk.StringVar] = None
    
    def show(self):
        """Show the articles list window."""
        if self._window is not None:
            self._window.lift()
            self._window.focus_force()
            self._refresh_articles()
            return
        
        self._create_window()
    
    def _create_window(self):
        """Create the articles list window."""
        self._window = tk.Toplevel(self._parent)
        self._window.title("All Articles")
        self._window.geometry("700x500")
        self._window.minsize(500, 300)
        self._window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Center on screen
        self._window.update_idletasks()
        x = (self._window.winfo_screenwidth() - 700) // 2
        y = (self._window.winfo_screenheight() - 500) // 2
        self._window.geometry(f"+{x}+{y}")
        
        # Configure theme
        is_dark = settings.theme == "dark"
        bg_color = "#1a1a2e" if is_dark else "#f5f5f5"
        fg_color = "#eaeaea" if is_dark else "#222222"
        self._window.configure(bg=bg_color)
        
        # Header with filter
        header_frame = tk.Frame(self._window, bg=bg_color)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(
            header_frame,
            text="🔍 Filter:",
            bg=bg_color,
            fg=fg_color,
            font=("", 10),
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        self._filter_var = tk.StringVar()
        self._filter_var.trace_add("write", lambda *args: self._apply_filter())
        
        filter_entry = tk.Entry(
            header_frame,
            textvariable=self._filter_var,
            width=40,
            font=("", 10),
        )
        filter_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Article count label
        self._count_label = tk.Label(
            header_frame,
            text="0 articles",
            bg=bg_color,
            fg=fg_color,
            font=("", 9),
        )
        self._count_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Refresh button
        refresh_btn = tk.Button(
            header_frame,
            text="↻ Refresh",
            command=self._refresh_articles,
            font=("", 9),
        )
        refresh_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Scrollable frame for articles
        container = tk.Frame(self._window, bg=bg_color)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Canvas and scrollbar
        self._canvas = tk.Canvas(container, bg=bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self._canvas.yview)
        
        self._scrollable_frame = tk.Frame(self._canvas, bg=bg_color)
        self._scrollable_frame.bind(
            "<Configure>",
            lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all"))
        )
        
        self._canvas.create_window((0, 0), window=self._scrollable_frame, anchor="nw")
        self._canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mouse wheel scrolling
        self._canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Load articles
        self._refresh_articles()
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling."""
        if self._window and self._window.winfo_exists():
            self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    
    def _refresh_articles(self):
        """Refresh the articles list."""
        if self._get_articles:
            self._articles = self._get_articles()
        else:
            self._articles = []
        
        self._apply_filter()
    
    def _apply_filter(self):
        """Apply filter and rebuild the list."""
        filter_text = self._filter_var.get().lower() if self._filter_var else ""
        
        if filter_text:
            self._filtered_articles = [
                a for a in self._articles
                if filter_text in a.title.lower()
                or filter_text in (a.description or "").lower()
                or filter_text in a.source_name.lower()
                or filter_text in a.category.display_name.lower()
            ]
        else:
            self._filtered_articles = self._articles.copy()
        
        self._rebuild_list()
    
    def _rebuild_list(self):
        """Rebuild the articles list UI."""
        # Clear existing widgets
        for widget in self._scrollable_frame.winfo_children():
            widget.destroy()
        
        # Update count
        self._count_label.configure(text=f"{len(self._filtered_articles)} articles")
        
        is_dark = settings.theme == "dark"
        bg_color = "#1a1a2e" if is_dark else "#f5f5f5"
        fg_color = "#eaeaea" if is_dark else "#222222"
        secondary_fg = "#888888" if is_dark else "#666666"
        
        if not self._filtered_articles:
            no_articles_label = tk.Label(
                self._scrollable_frame,
                text="No articles found",
                bg=bg_color,
                fg=secondary_fg,
                font=("", 12),
                pady=50,
            )
            no_articles_label.pack(fill=tk.X)
            return
        
        # Create article rows
        for i, article in enumerate(self._filtered_articles):
            self._create_article_row(article, i, bg_color, fg_color, secondary_fg)
    
    def _create_article_row(
        self,
        article: Article,
        index: int,
        bg_color: str,
        fg_color: str,
        secondary_fg: str,
    ):
        """Create a single article row."""
        is_dark = settings.theme == "dark"
        
        # Alternating row colors
        if index % 2 == 0:
            row_bg = "#252540" if is_dark else "#e8e8e8"
        else:
            row_bg = bg_color
        
        # Get sentiment color for indicator
        if is_dark:
            sentiment_color = article.sentiment.dark_theme_bg
        else:
            sentiment_color = article.sentiment.color
        
        # Row frame
        row_frame = tk.Frame(self._scrollable_frame, bg=row_bg, cursor="hand2")
        row_frame.pack(fill=tk.X, pady=1)
        
        # Sentiment color bar
        sentiment_bar = tk.Frame(row_frame, bg=sentiment_color, width=8)
        sentiment_bar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Content frame
        content_frame = tk.Frame(row_frame, bg=row_bg, padx=10, pady=8)
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Top row: category icon, source, time
        top_row = tk.Frame(content_frame, bg=row_bg)
        top_row.pack(fill=tk.X)
        
        # Category icon
        icon_label = tk.Label(
            top_row,
            text=article.category.icon_char,
            bg=row_bg,
            fg=fg_color,
            font=("", 12),
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 5))
        
        # Source and time
        meta_text = f"{article.source_name} · {article.get_relative_time()}"
        meta_label = tk.Label(
            top_row,
            text=meta_text,
            bg=row_bg,
            fg=secondary_fg,
            font=("", 9),
            anchor="w",
        )
        meta_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Category badge
        category_label = tk.Label(
            top_row,
            text=article.category.display_name,
            bg=row_bg,
            fg=secondary_fg,
            font=("", 8),
        )
        category_label.pack(side=tk.RIGHT)
        
        # Title
        title_label = tk.Label(
            content_frame,
            text=article.get_truncated_title(80),
            bg=row_bg,
            fg=fg_color,
            font=("", 11, "bold"),
            anchor="w",
            justify=tk.LEFT,
        )
        title_label.pack(fill=tk.X, pady=(4, 0))
        
        # Description (if available)
        if article.description:
            desc_text = article.description[:150]
            if len(article.description) > 150:
                desc_text += "..."
            desc_label = tk.Label(
                content_frame,
                text=desc_text,
                bg=row_bg,
                fg=secondary_fg,
                font=("", 9),
                anchor="w",
                justify=tk.LEFT,
                wraplength=600,
            )
            desc_label.pack(fill=tk.X, pady=(2, 0))
        
        # Bind click to open article
        def on_click(event, url=article.url):
            webbrowser.open(url)
        
        for widget in [row_frame, content_frame, icon_label, meta_label, 
                       category_label, title_label, sentiment_bar]:
            widget.bind("<Button-1>", on_click)
        
        if article.description:
            desc_label.bind("<Button-1>", on_click)
        
        # Hover effect
        def on_enter(event):
            for w in [row_frame, content_frame, top_row]:
                w.configure(bg="#3a3a5a" if is_dark else "#d0d0d0")
            for w in [icon_label, meta_label, category_label, title_label, sentiment_bar]:
                try:
                    w.configure(bg="#3a3a5a" if is_dark else "#d0d0d0")
                except:
                    pass
            if article.description:
                try:
                    desc_label.configure(bg="#3a3a5a" if is_dark else "#d0d0d0")
                except:
                    pass
        
        def on_leave(event):
            for w in [row_frame, content_frame, top_row]:
                w.configure(bg=row_bg)
            for w in [icon_label, meta_label, category_label, title_label]:
                try:
                    w.configure(bg=row_bg)
                except:
                    pass
            sentiment_bar.configure(bg=sentiment_color)
            if article.description:
                try:
                    desc_label.configure(bg=row_bg)
                except:
                    pass
        
        row_frame.bind("<Enter>", on_enter)
        row_frame.bind("<Leave>", on_leave)
    
    def _on_close(self):
        """Handle window close."""
        if self._window:
            # Unbind mousewheel
            try:
                self._canvas.unbind_all("<MouseWheel>")
            except:
                pass
            self._window.destroy()
            self._window = None


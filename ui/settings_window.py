"""
Settings window for NewsBand.
Tabbed dialog for configuring categories, appearance, and refresh settings.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional

from config.settings import settings


class SettingsWindow:
    """Settings dialog window."""
    
    def __init__(
        self,
        parent: Optional[tk.Tk] = None,
        on_save: Optional[Callable] = None,
    ):
        self._parent = parent
        self._on_save = on_save
        self._window: Optional[tk.Toplevel] = None
        
        # Store widget references for reading values
        self._category_vars = {}
        self._keyword_listbox = None
        self._keyword_entry = None
        self._position_var = None
        self._size_var = None
        self._theme_var = None
        self._refresh_var = None
        self._rotation_var = None
        self._sentiment_var = None
        self._hide_negative_var = None
    
    def show(self):
        """Show the settings window."""
        if self._window is not None:
            self._window.lift()
            self._window.focus_force()
            return
        
        self._create_window()
    
    def _create_window(self):
        """Create the settings window."""
        self._window = tk.Toplevel(self._parent)
        self._window.title("NewsBand Settings")
        self._window.geometry("500x450")
        self._window.resizable(False, False)
        self._window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Make it modal
        self._window.transient(self._parent)
        self._window.grab_set()
        
        # Center on screen
        self._window.update_idletasks()
        x = (self._window.winfo_screenwidth() - 500) // 2
        y = (self._window.winfo_screenheight() - 450) // 2
        self._window.geometry(f"+{x}+{y}")
        
        # Create notebook (tabs)
        notebook = ttk.Notebook(self._window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self._create_sources_tab(notebook)
        self._create_appearance_tab(notebook)
        self._create_refresh_tab(notebook)
        self._create_ai_tab(notebook)
        
        # Buttons frame
        btn_frame = tk.Frame(self._window)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(btn_frame, text="Cancel", command=self._on_close).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Save", command=self._on_save_click).pack(side=tk.RIGHT, padx=5)
    
    def _create_sources_tab(self, notebook: ttk.Notebook):
        """Create Sources & Topics tab."""
        frame = ttk.Frame(notebook, padding=10)
        notebook.add(frame, text="Sources & Topics")
        
        # Categories section
        cat_label = ttk.Label(frame, text="Categories:", font=("", 10, "bold"))
        cat_label.pack(anchor=tk.W, pady=(0, 5))
        
        cat_frame = ttk.Frame(frame)
        cat_frame.pack(fill=tk.X, pady=(0, 15))
        
        categories = [
            ("general", "Global / World"),
            ("business", "Business / Markets"),
            ("science", "Science"),
            ("technology", "Technology"),
            ("health", "Health"),
            ("entertainment", "Entertainment"),
            ("sports", "Sports"),
            ("politics", "Politics"),
        ]
        
        enabled = settings.categories_enabled
        
        for i, (value, label) in enumerate(categories):
            var = tk.BooleanVar(value=value in enabled)
            self._category_vars[value] = var
            cb = ttk.Checkbutton(cat_frame, text=label, variable=var)
            cb.grid(row=i // 2, column=i % 2, sticky=tk.W, padx=10, pady=2)
        
        # Keywords section
        kw_label = ttk.Label(frame, text="Keywords (prioritize matching stories):", font=("", 10, "bold"))
        kw_label.pack(anchor=tk.W, pady=(10, 5))
        
        kw_frame = ttk.Frame(frame)
        kw_frame.pack(fill=tk.BOTH, expand=True)
        
        # Keyword listbox with scrollbar
        list_frame = ttk.Frame(kw_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self._keyword_listbox = tk.Listbox(list_frame, height=6, yscrollcommand=scrollbar.set)
        self._keyword_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self._keyword_listbox.yview)
        
        # Populate existing keywords
        for kw in settings.keywords:
            self._keyword_listbox.insert(tk.END, kw)
        
        # Add/Remove keyword controls
        entry_frame = ttk.Frame(kw_frame)
        entry_frame.pack(fill=tk.X)
        
        self._keyword_entry = ttk.Entry(entry_frame)
        self._keyword_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self._keyword_entry.bind("<Return>", lambda e: self._add_keyword())
        
        ttk.Button(entry_frame, text="Add", command=self._add_keyword, width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(entry_frame, text="Remove", command=self._remove_keyword, width=8).pack(side=tk.LEFT, padx=2)
    
    def _add_keyword(self):
        """Add a keyword to the list."""
        keyword = self._keyword_entry.get().strip()
        if keyword and keyword not in self._keyword_listbox.get(0, tk.END):
            self._keyword_listbox.insert(tk.END, keyword)
            self._keyword_entry.delete(0, tk.END)
    
    def _remove_keyword(self):
        """Remove selected keyword from the list."""
        selection = self._keyword_listbox.curselection()
        if selection:
            self._keyword_listbox.delete(selection[0])
    
    def _create_appearance_tab(self, notebook: ttk.Notebook):
        """Create Appearance tab."""
        frame = ttk.Frame(notebook, padding=10)
        notebook.add(frame, text="Appearance")
        
        # Position
        pos_label = ttk.Label(frame, text="Banner Position:", font=("", 10, "bold"))
        pos_label.pack(anchor=tk.W, pady=(0, 5))
        
        self._position_var = tk.StringVar(value=settings.banner_position)
        pos_frame = ttk.Frame(frame)
        pos_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Radiobutton(pos_frame, text="Bottom of screen", variable=self._position_var, value="bottom").pack(anchor=tk.W)
        ttk.Radiobutton(pos_frame, text="Top of screen", variable=self._position_var, value="top").pack(anchor=tk.W)
        
        # Size
        size_label = ttk.Label(frame, text="Banner Size:", font=("", 10, "bold"))
        size_label.pack(anchor=tk.W, pady=(0, 5))
        
        self._size_var = tk.StringVar(value=settings.banner_size)
        size_frame = ttk.Frame(frame)
        size_frame.pack(fill=tk.X, pady=(0, 15))
        
        for size in ["small", "medium", "large"]:
            ttk.Radiobutton(size_frame, text=size.capitalize(), variable=self._size_var, value=size).pack(side=tk.LEFT, padx=10)
        
        # Theme
        theme_label = ttk.Label(frame, text="Theme:", font=("", 10, "bold"))
        theme_label.pack(anchor=tk.W, pady=(0, 5))
        
        self._theme_var = tk.StringVar(value=settings.theme)
        theme_frame = ttk.Frame(frame)
        theme_frame.pack(fill=tk.X)
        
        ttk.Radiobutton(theme_frame, text="Dark", variable=self._theme_var, value="dark").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(theme_frame, text="Light", variable=self._theme_var, value="light").pack(side=tk.LEFT, padx=10)
    
    def _create_refresh_tab(self, notebook: ttk.Notebook):
        """Create Refresh & Performance tab."""
        frame = ttk.Frame(notebook, padding=10)
        notebook.add(frame, text="Refresh")
        
        # Refresh interval
        refresh_label = ttk.Label(frame, text="Refresh Interval (minutes):", font=("", 10, "bold"))
        refresh_label.pack(anchor=tk.W, pady=(0, 5))
        
        self._refresh_var = tk.IntVar(value=settings.refresh_interval_minutes)
        refresh_frame = ttk.Frame(frame)
        refresh_frame.pack(fill=tk.X, pady=(0, 20))
        
        refresh_scale = ttk.Scale(
            refresh_frame,
            from_=5,
            to=30,
            variable=self._refresh_var,
            orient=tk.HORIZONTAL,
            length=300,
        )
        refresh_scale.pack(side=tk.LEFT)
        
        self._refresh_label = ttk.Label(refresh_frame, text=f"{settings.refresh_interval_minutes} min")
        self._refresh_label.pack(side=tk.LEFT, padx=10)
        
        refresh_scale.configure(command=self._update_refresh_label)
        
        # Rotation interval
        rotation_label = ttk.Label(frame, text="Headline Rotation (seconds):", font=("", 10, "bold"))
        rotation_label.pack(anchor=tk.W, pady=(0, 5))
        
        self._rotation_var = tk.IntVar(value=settings.rotation_interval_seconds)
        rotation_frame = ttk.Frame(frame)
        rotation_frame.pack(fill=tk.X)
        
        rotation_scale = ttk.Scale(
            rotation_frame,
            from_=5,
            to=30,
            variable=self._rotation_var,
            orient=tk.HORIZONTAL,
            length=300,
        )
        rotation_scale.pack(side=tk.LEFT)
        
        self._rotation_label = ttk.Label(rotation_frame, text=f"{settings.rotation_interval_seconds} sec")
        self._rotation_label.pack(side=tk.LEFT, padx=10)
        
        rotation_scale.configure(command=self._update_rotation_label)
    
    def _update_refresh_label(self, value):
        """Update refresh interval label."""
        self._refresh_label.configure(text=f"{int(float(value))} min")
    
    def _update_rotation_label(self, value):
        """Update rotation interval label."""
        self._rotation_label.configure(text=f"{int(float(value))} sec")
    
    def _create_ai_tab(self, notebook: ttk.Notebook):
        """Create AI & Sentiment tab."""
        frame = ttk.Frame(notebook, padding=10)
        notebook.add(frame, text="AI & Sentiment")
        
        # Sentiment toggle
        self._sentiment_var = tk.BooleanVar(value=settings.sentiment_enabled)
        sentiment_cb = ttk.Checkbutton(
            frame,
            text="Use AI sentiment classification",
            variable=self._sentiment_var,
        )
        sentiment_cb.pack(anchor=tk.W, pady=(0, 10))
        
        # Info text
        info_text = """When enabled, NewsBand uses OpenAI to analyze the sentiment 
of each headline and color-code them:

  • Orange: Negative/concerning news
  • Grey: Neutral news  
  • Blue: Positive/uplifting news

When disabled, a simple keyword-based heuristic is used instead."""
        
        info_label = ttk.Label(frame, text=info_text, justify=tk.LEFT, foreground="gray")
        info_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Hide negative toggle
        self._hide_negative_var = tk.BooleanVar(value=settings.hide_negative)
        hide_cb = ttk.Checkbutton(
            frame,
            text="Hide highly negative stories",
            variable=self._hide_negative_var,
        )
        hide_cb.pack(anchor=tk.W, pady=(0, 10))
        
        hide_info = "When enabled, stories classified as negative will not be shown."
        hide_label = ttk.Label(frame, text=hide_info, foreground="gray")
        hide_label.pack(anchor=tk.W)
        
        # API status
        status_frame = ttk.LabelFrame(frame, text="API Status", padding=10)
        status_frame.pack(fill=tk.X, pady=(20, 0))
        
        newsapi_status = "✓ Configured" if settings.get_newsapi_key() else "✗ Not configured"
        newsapi_color = "green" if settings.get_newsapi_key() else "red"
        ttk.Label(status_frame, text=f"TheNewsAPI: {newsapi_status}", foreground=newsapi_color).pack(anchor=tk.W)
        
        openai_status = "✓ Configured" if settings.get_openai_key() else "✗ Not configured"
        openai_color = "green" if settings.get_openai_key() else "red"
        ttk.Label(status_frame, text=f"OpenAI: {openai_status}", foreground=openai_color).pack(anchor=tk.W)
        
        ttk.Label(
            status_frame,
            text="Edit .env file to configure API keys",
            foreground="gray",
            font=("", 8),
        ).pack(anchor=tk.W, pady=(5, 0))
    
    def _on_save_click(self):
        """Handle save button click."""
        # Gather values
        categories = [cat for cat, var in self._category_vars.items() if var.get()]
        keywords = list(self._keyword_listbox.get(0, tk.END))
        
        if not categories:
            messagebox.showwarning("Warning", "Please select at least one category.")
            return
        
        # Save settings
        settings.update(
            categories_enabled=categories,
            keywords=keywords,
            banner_position=self._position_var.get(),
            banner_size=self._size_var.get(),
            theme=self._theme_var.get(),
            refresh_interval_minutes=int(self._refresh_var.get()),
            rotation_interval_seconds=int(self._rotation_var.get()),
            sentiment_enabled=self._sentiment_var.get(),
            hide_negative=self._hide_negative_var.get(),
        )
        
        # Notify callback
        if self._on_save:
            self._on_save()
        
        self._on_close()
    
    def _on_close(self):
        """Handle window close."""
        if self._window:
            self._window.grab_release()
            self._window.destroy()
            self._window = None


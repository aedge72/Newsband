"""
System tray icon for NewsBand.
Provides quick access to controls and settings.
"""

import threading
from typing import Callable, Optional

from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as Item


class TrayIcon:
    """System tray icon with menu."""
    
    def __init__(
        self,
        on_show_hide: Optional[Callable] = None,
        on_settings: Optional[Callable] = None,
        on_quit: Optional[Callable] = None,
        on_pause: Optional[Callable[[int], None]] = None,
        on_resume: Optional[Callable] = None,
    ):
        self._on_show_hide = on_show_hide
        self._on_settings = on_settings
        self._on_quit = on_quit
        self._on_pause = on_pause
        self._on_resume = on_resume
        
        self._icon: Optional[pystray.Icon] = None
        self._is_visible = True
        self._is_paused = False
        self._thread: Optional[threading.Thread] = None
    
    def _create_icon_image(self) -> Image.Image:
        """Create a simple icon image."""
        # Create a 64x64 image with a news-like icon
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Background circle
        draw.ellipse([4, 4, size-4, size-4], fill='#3498DB')
        
        # Simple "N" letter for News
        draw.rectangle([18, 16, 24, 48], fill='white')  # Left bar
        draw.rectangle([40, 16, 46, 48], fill='white')  # Right bar
        draw.polygon([(24, 16), (40, 48), (40, 40), (24, 24)], fill='white')  # Diagonal
        
        return image
    
    def _create_menu(self) -> pystray.Menu:
        """Create the tray menu."""
        return pystray.Menu(
            Item(
                "Show/Hide Banner",
                self._toggle_visibility,
                default=True,
            ),
            pystray.Menu.SEPARATOR,
            Item("Pause 30 minutes", lambda: self._pause(30)),
            Item("Pause 1 hour", lambda: self._pause(60)),
            Item("Resume", self._resume),
            pystray.Menu.SEPARATOR,
            Item("Settings", self._open_settings),
            pystray.Menu.SEPARATOR,
            Item("Quit", self._quit),
        )
    
    def _toggle_visibility(self, icon=None, item=None):
        """Toggle banner visibility."""
        self._is_visible = not self._is_visible
        if self._on_show_hide:
            self._on_show_hide()
    
    def _pause(self, minutes: int):
        """Pause for specified minutes."""
        self._is_paused = True
        if self._on_pause:
            self._on_pause(minutes)
    
    def _resume(self, icon=None, item=None):
        """Resume from pause."""
        self._is_paused = False
        if self._on_resume:
            self._on_resume()
    
    def _open_settings(self, icon=None, item=None):
        """Open settings window."""
        if self._on_settings:
            self._on_settings()
    
    def _quit(self, icon=None, item=None):
        """Quit the application."""
        self.stop()
        if self._on_quit:
            self._on_quit()
    
    def start(self):
        """Start the tray icon in a separate thread."""
        self._icon = pystray.Icon(
            "NewsBand",
            self._create_icon_image(),
            "NewsBand - Click for menu",
            menu=self._create_menu(),
        )
        
        # Run in a separate thread
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()
    
    def stop(self):
        """Stop the tray icon."""
        if self._icon:
            self._icon.stop()
            self._icon = None
    
    def update_tooltip(self, text: str):
        """Update the tray icon tooltip."""
        if self._icon:
            self._icon.title = text
    
    @property
    def is_visible(self) -> bool:
        """Get visibility state."""
        return self._is_visible
    
    @property
    def is_paused(self) -> bool:
        """Get paused state."""
        return self._is_paused


#!/usr/bin/env python3
"""
Overlay Program - Displays semi-transparent text on top of other windows.
"""

import tkinter as tk
from tkinter import font
import sys
import os
import threading
import ctypes
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class Overlay:
    # Transparent color key used to make window corners invisible
    TRANSPARENT_COLOR = "#000001"

    def __init__(self, text="Overlay", position="top-right", opacity=0.7, font_size=16, file_to_watch=None, read_file=False, window_width=300, window_height=100, corner_radius=0, clickable=True):
        """
        Initialize the overlay window.
        
        Args:
            text: Text to display
            position: One of 'top-left', 'top-right', 'bottom-left', 'bottom-right', 'center'
            opacity: Window opacity (0.0 to 1.0)
            font_size: Size of the font
            file_to_watch: Path to file to monitor for changes
            read_file: If True, read the file content and display it; if False, display file path
            window_width: Width of the window in pixels
            window_height: Height of the window in pixels
            corner_radius: Corner radius for rounded corners (0 for no rounding)
            clickable: If False, window is transparent to mouse clicks (not clickable)
        """
        self.text = text
        self.position = position
        self.opacity = opacity
        self.font_size = font_size
        self.file_to_watch = file_to_watch
        self.read_file = read_file
        self.window_width = window_width
        self.window_height = window_height
        self.corner_radius = corner_radius
        self.clickable = clickable
        self._observer = None
        self._file_handler = None
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Overlay")
        
        # Set window attributes for overlay behavior
        self.root.attributes("-topmost", True)  # Always on top
        self.root.attributes("-alpha", self.opacity)  # Set transparency
        
        # Remove window border/decorations
        self.root.overrideredirect(True)
        
        # Set default window size
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        
        if self.corner_radius > 0:
            # Use a transparent color key so corners outside the rounded rect are invisible
            bg_color = "black"
            self.root.configure(bg=self.TRANSPARENT_COLOR)
            self.root.attributes("-transparentcolor", self.TRANSPARENT_COLOR)
            canvas_bg = self.TRANSPARENT_COLOR
        else:
            bg_color = "black"
            self.root.configure(bg="black")
            canvas_bg = "black"
        
        # Create canvas for text
        self.canvas = tk.Canvas(
            self.root,
            bg=canvas_bg,
            highlightthickness=0,
            width=self.window_width,
            height=self.window_height
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Create rounded rectangle if corner_radius > 0
        if self.corner_radius > 0:
            self._create_rounded_rectangle(0, 0, self.window_width, self.window_height, self.corner_radius, fill=bg_color, outline=bg_color)
        
        # Create text item
        self.text_id = self.canvas.create_text(
            self.window_width // 2, self.window_height // 2,
            text=self.text,
            fill="white",
            font=("Arial", self.font_size, "bold"),
            anchor="center"
        )
        
        # Bind events (only if clickable)
        if self.clickable:
            self.root.bind("<Button-1>", self.on_click)
            self.root.bind("<B1-Motion>", self.on_drag)
            self.root.bind("<Button-3>", self.on_right_click)
        
        # Position the window
        self.position_window()
        
        if not self.clickable:
            # Apply WS_EX_TRANSPARENT after window is fully created and positioned
            self.root.after(0, self._set_transparent_style)
        
        # Start file monitoring if file_to_watch is provided
        if self.file_to_watch:
            self._start_file_monitoring()
            # Read initial content from file if read_file is True
            if self.read_file:
                try:
                    if os.path.exists(self.file_to_watch):
                        with open(self.file_to_watch, 'r', encoding='utf-8') as f:
                            content = f.read()
                        self.update_text(content)
                    else:
                        self.update_text("File not found")
                except Exception:
                    pass
    
    def _create_rounded_rectangle(self, x1, y1, x2, y2, radius, **kwargs):
        """Create a rounded rectangle on the canvas."""
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1
        ]
        return self.canvas.create_polygon(points, **kwargs, smooth=True, splinesteps=36)
    
    def position_window(self):
        """Position the overlay window based on the specified position."""
        self.root.update_idletasks()
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Calculate position based on position parameter
        positions = {
            "top-left": (10, 10),
            "top-right": (screen_width - self.window_width - 10, 10),
            "bottom-left": (10, screen_height - self.window_height - 10),
            "bottom-right": (screen_width - self.window_width - 10, screen_height - self.window_height - 10),
            "center": ((screen_width - self.window_width) // 2, (screen_height - self.window_height) // 2)
        }
        
        if self.position in positions:
            x, y = positions[self.position]
            self.root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")
        else:
            # Default to top-right
            self.root.geometry(f"{self.window_width}x{self.window_height}+{screen_width - self.window_width - 10}+10")
    
    def _set_transparent_style(self):
        """Set WS_EX_TRANSPARENT + WS_EX_LAYERED extended styles to make window
        pass mouse events through to windows underneath."""
        try:
            # WS_EX_TRANSPARENT requires WS_EX_LAYERED to work for click-through
            GWL_EXSTYLE = -20
            WS_EX_TRANSPARENT = 0x00000020
            WS_EX_LAYERED = 0x00080000

            user32 = ctypes.windll.user32

            # winfo_id() returns the HWND of the Tk internal child window.
            # We need the top-level window HWND, which is its ancestor.
            child_hwnd = self.root.winfo_id()
            hwnd = user32.GetAncestor(child_hwnd, 2)  # GA_ROOT = 2
            if hwnd == 0:
                hwnd = child_hwnd

            ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            # Both WS_EX_LAYERED and WS_EX_TRANSPARENT are required for click-through
            new_ex_style = ex_style | WS_EX_LAYERED | WS_EX_TRANSPARENT
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_ex_style)
        except Exception:
            pass
    
    def update_text(self, new_text):
        """Update the displayed text."""
        self.canvas.itemconfig(self.text_id, text=new_text)
    
    def set_opacity(self, opacity):
        """Set window opacity (0.0 to 1.0)."""
        self.opacity = max(0.0, min(1.0, opacity))
        self.root.attributes("-alpha", self.opacity)
    
    def hide(self):
        """Hide the overlay."""
        self.root.withdraw()
    
    def show(self):
        """Show the overlay."""
        self.root.deiconify()
    
    def quit(self):
        """Quit the overlay."""
        self._stop_file_monitoring()
        self.root.quit()
        self.root.destroy()
    
    def on_click(self, event):
        """Handle left-click events."""
        self.drag_start_x = event.x
        self.drag_start_y = event.y
    
    def on_drag(self, event):
        """Handle drag events to move the window."""
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")
    
    def on_right_click(self, event):
        """Show context menu on right-click."""
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Hide", command=self.hide)
        menu.add_command(label="Show", command=self.show)
        menu.add_separator()
        menu.add_command(label="Quit", command=self.quit)
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
    
    def run(self):
        """Run the overlay main loop."""
        self.root.mainloop()
    
    class _FileChangeHandler(FileSystemEventHandler):
        """Handler for file system events."""
        def __init__(self, overlay_instance):
            super().__init__()
            self.overlay = overlay_instance
            # Store absolute path for comparison
            self.watched_path = os.path.abspath(overlay_instance.file_to_watch)
        
        def on_modified(self, event):
            if not event.is_directory and os.path.abspath(event.src_path) == self.watched_path:
                self._update_text()
        
        def on_created(self, event):
            if not event.is_directory and os.path.abspath(event.src_path) == self.watched_path:
                self._update_text()
        
        def _update_text(self):
            """Update text from file in main thread."""
            if self.overlay.read_file:
                try:
                    with open(self.overlay.file_to_watch, 'r', encoding='utf-8') as f:
                        content = f.read()
                    self.overlay.root.after(0, lambda c=content: self.overlay.update_text(c))
                except Exception:
                    pass
            else:
                self.overlay.root.after(0, lambda: self.overlay.update_text(self.overlay.file_to_watch))
    
    def _start_file_monitoring(self):
        """Start file monitoring using watchdog observer."""
        if not self.file_to_watch:
            return
        try:
            self._file_handler = self._FileChangeHandler(self)
            self._observer = Observer()
            # Get directory path from file path
            file_dir = os.path.dirname(os.path.abspath(self.file_to_watch))
            if not file_dir:
                file_dir = "."
            self._observer.schedule(self._file_handler, file_dir, recursive=False)
            self._observer.start()
        except Exception:
            pass
    
    def _stop_file_monitoring(self):
        """Stop file monitoring observer."""
        if self._observer:
            self._observer.stop()
            self._observer.join(timeout=1.0)
            self._observer = None
        self._file_handler = None


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Display semi-transparent overlay text")
    parser.add_argument("-t", "--text", default="Overlay", help="Text to display")
    parser.add_argument("-p", "--position", 
                        choices=["top-left", "top-right", "bottom-left", "bottom-right", "center"],
                        default="top-right",
                        help="Position on screen")
    parser.add_argument("-o", "--opacity", type=float, default=0.7,
                        help="Window opacity (0.0 to 1.0)")
    parser.add_argument("-s", "--font-size", type=int, default=16,
                        help="Font size")
    parser.add_argument("-w", "--width", type=int, default=300,
                        help="Window width in pixels")
    parser.add_argument("-H", "--height", type=int, default=100,
                        help="Window height in pixels")
    parser.add_argument("-c", "--corner-radius", type=int, default=0,
                        help="Corner radius for rounded corners (0 for no rounding)")
    parser.add_argument("-f", "--file", help="File path to monitor for changes")
    parser.add_argument("-r", "--read-file", action="store_true",
                        help="Read file content and display it (use with -f)")
    parser.add_argument("-nc", "--no-clickable", action="store_true",
                        help="Make overlay non-clickable (transparent to mouse events)")
    
    args = parser.parse_args()
    
    overlay = Overlay(
        text=args.text,
        position=args.position,
        opacity=args.opacity,
        font_size=args.font_size,
        file_to_watch=args.file,
        read_file=args.read_file,
        window_width=args.width,
        window_height=args.height,
        corner_radius=args.corner_radius,
        clickable=not args.no_clickable
    )
    
    try:
        overlay.run()
    except KeyboardInterrupt:
        overlay.quit()


if __name__ == "__main__":
    main()

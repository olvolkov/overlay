#!/usr/bin/env python3
"""
Overlay Program - Displays semi-transparent text on top of other windows.
"""

import tkinter as tk
from tkinter import font
import sys
import time


class Overlay:
    def __init__(self, text="Overlay", position="top-right", opacity=0.7, font_size=16):
        """
        Initialize the overlay window.
        
        Args:
            text: Text to display
            position: One of 'top-left', 'top-right', 'bottom-left', 'bottom-right', 'center'
            opacity: Window opacity (0.0 to 1.0)
            font_size: Size of the font
        """
        self.text = text
        self.position = position
        self.opacity = opacity
        self.font_size = font_size
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Overlay")
        
        # Set window attributes for overlay behavior
        self.root.attributes("-topmost", True)  # Always on top
        self.root.attributes("-alpha", self.opacity)  # Set transparency
        self.root.configure(bg="black")
        
        # Remove window border/decorations
        self.root.overrideredirect(True)
        
        # Set default window size
        self.root.geometry("300x100")
        
        # Create canvas for text
        self.canvas = tk.Canvas(
            self.root,
            bg="black",
            highlightthickness=0,
            width=300,
            height=100
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Create text item
        self.text_id = self.canvas.create_text(
            150, 50,
            text=self.text,
            fill="white",
            font=("Arial", self.font_size, "bold"),
            anchor="center"
        )
        
        # Bind events
        self.root.bind("<Button-1>", self.on_click)
        self.root.bind("<B1-Motion>", self.on_drag)
        self.root.bind("<Button-3>", self.on_right_click)
        
        # Position the window
        self.position_window()
    
    def position_window(self):
        """Position the overlay window based on the specified position."""
        self.root.update_idletasks()
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        window_width = 300
        window_height = 100
        
        # Calculate position based on position parameter
        positions = {
            "top-left": (10, 10),
            "top-right": (screen_width - window_width - 10, 10),
            "bottom-left": (10, screen_height - window_height - 10),
            "bottom-right": (screen_width - window_width - 10, screen_height - window_height - 10),
            "center": ((screen_width - window_width) // 2, (screen_height - window_height) // 2)
        }
        
        if self.position in positions:
            x, y = positions[self.position]
            self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        else:
            # Default to top-right
            self.root.geometry(f"{window_width}x{window_height}+{screen_width - window_width - 10}+10")
    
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
    
    args = parser.parse_args()
    
    overlay = Overlay(
        text=args.text,
        position=args.position,
        opacity=args.opacity,
        font_size=args.font_size
    )
    
    try:
        overlay.run()
    except KeyboardInterrupt:
        overlay.quit()


if __name__ == "__main__":
    main()

import sys
import os
import tkinter as tk

# Add project root to python path to avoid module import errors
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.interface import DeckAiApp

if __name__ == "__main__":
    root = tk.Tk()
    app = DeckAiApp(root)
    root.mainloop()

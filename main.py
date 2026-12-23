# Entry point for the Double-Slit Interference Simulator.

import tkinter as tk
from gui.main_window import DoubleSlitApp

def main():
    """
    Launch the tkinter GUI application.
    """
    root = tk.Tk()
    DoubleSlitApp(root)
    root.mainloop()
    
if __name__ == "__main__":
    main()
# app.py
from gui import PickleballApp
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = PickleballApp(root)
    root.mainloop()
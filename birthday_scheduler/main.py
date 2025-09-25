import tkinter as tk
from gui import BirthdayGUI


def main():
    root = tk.Tk()
    app = BirthdayGUI(root)

    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    root.mainloop()


if __name__ == "__main__":
    main()
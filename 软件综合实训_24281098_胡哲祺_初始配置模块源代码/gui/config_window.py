"""Backward-compatible launcher for the redesigned main window."""

from gui.main_window import MainWindow


class ConfigWindow(MainWindow):
    """Legacy alias kept for compatibility with older imports."""


if __name__ == "__main__":
    app = ConfigWindow()
    app.mainloop()

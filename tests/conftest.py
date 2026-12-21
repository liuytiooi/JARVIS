import tkinter as tk

import pytest


@pytest.fixture(scope="session")
def shared_tk_root():
    """One Tk interpreter for the whole test session.

    Creating and destroying multiple `tk.Tk()` root instances within a
    single process turned out to be unreliable on this machine's Tcl/Tk
    build (intermittent "couldn't read file ...tcl" errors starting on the
    second or third root created in the same process, a different file
    missing each time). Sharing one root avoids it, and matches how the
    real app (`main.py`) only ever creates one root anyway.
    """
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display available for Tk: {exc}")
    root.withdraw()
    yield root
    root.destroy()

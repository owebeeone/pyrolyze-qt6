"""Scoped desktop input, scheduling and native dialogs for PyRolyze applications."""
from contextlib import contextmanager
from functools import partial
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QTimer, Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox, QApplication, QDialog, QFileDialog, QInputDialog, QLineEdit,
    QMessageBox, QPlainTextEdit, QTextEdit, QWidget,
)


def single_shot(callback):
    timer = QTimer()
    timer.setSingleShot(True)
    timer.timeout.connect(callback)
    return timer


def defer(milliseconds, callback):
    QTimer.singleShot(milliseconds, callback)


def open_file(title, pattern):
    return QFileDialog.getOpenFileName(QApplication.activeWindow(), title, "", pattern)[0]


def prompt_text(title, prompt, value):
    text, ok = QInputDialog.getText(QApplication.activeWindow(), title, prompt, text=value)
    return text if ok else None


def warning(title, message):
    QMessageBox.warning(QApplication.activeWindow(), title, message)


def confirm(title, message):
    return QMessageBox.question(QApplication.activeWindow(), title, message,
                                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) == QMessageBox.Yes


def confirm_open(title, message, details, alternate):
    """Return open, alternate or cancel. Never interpret a user-supplied path as HTML."""
    box = QMessageBox(QApplication.activeWindow())
    box.setWindowTitle(title)
    box.setTextFormat(Qt.PlainText)
    box.setText(message)
    box.setInformativeText(details)
    box.setStandardButtons(QMessageBox.Open | QMessageBox.Cancel)
    box.setDefaultButton(QMessageBox.Cancel)
    edit = box.addButton(alternate, QMessageBox.ActionRole)
    result = box.exec()
    if box.clickedButton() is edit:
        return "alternate"
    return "open" if result == QMessageBox.Open else "cancel"


@contextmanager
def desktop_events(desk, root, *, suffixes, on_open, on_history):
    events = _DesktopEvents(desk, root, suffixes, on_open, on_history)
    root.host.app.installEventFilter(events)
    try:
        yield
    finally:
        root.host.app.removeEventFilter(events)


class _DesktopEvents(QObject):
    """Handle local file drops and history shortcuts for one desktop."""

    def __init__(self, desk, root, suffixes, on_open, on_history):
        super().__init__()
        self.suffixes = suffixes
        self.on_open = on_open
        self.on_history = on_history
        self.desk = desk
        self.root = root
        for window in root.windows:
            window.setAcceptDrops(True)

    def owns(self, window):
        # Torn-out tabs live in child windows outside the main Qt root.
        return window in self.root.windows or any(
            caption.window() is window for caption in self.desk.host.captions.values())

    def eventFilter(self, widget, event):
        kind = event.type()
        if kind in (QEvent.ShortcutOverride, QEvent.KeyPress):
            return self.shortcut(widget, event)
        if kind == QEvent.Show and isinstance(widget, QWidget) and widget.isWindow():
            if self.owns(widget):
                widget.setAcceptDrops(True)
        if kind not in (QEvent.DragEnter, QEvent.DragMove, QEvent.Drop):
            return False
        if (not isinstance(widget, QWidget) or not self.owns(widget.window())
                or not event.possibleActions() & Qt.CopyAction or not event.mimeData().hasUrls()):
            return False
        paths = [Path(url.toLocalFile()) for url in event.mimeData().urls() if url.isLocalFile()]
        models = [p for p in paths if p.suffix.lower() in self.suffixes]
        if not models:
            return False
        event.setDropAction(Qt.CopyAction)
        event.accept()
        if kind == QEvent.Drop:
            # Finish the native drag before showing dialogs or mounting tabs.
            self.desk.delivery.post(partial(self.open_files, tuple(dict.fromkeys(models))))
        return True

    def open_files(self, paths):
        for path in paths:
            if self.desk.stopping:
                break
            self.on_open(path)

    def shortcut(self, widget, event):
        if not isinstance(widget, QWidget) or not self.owns(widget.window()):
            return False
        mods = event.modifiers()
        if mods not in (Qt.ControlModifier, Qt.ControlModifier | Qt.ShiftModifier):
            return False
        if event.key() not in (Qt.Key_Z, Qt.Key_Y):
            return False
        focus = QApplication.focusWidget() or widget
        if isinstance(focus, (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox)):
            return False
        if QApplication.activeModalWidget() or isinstance(focus.window(), QDialog):
            return False
        event.accept()
        if event.type() == QEvent.KeyPress:
            self.on_history("undo" if event.key() == Qt.Key_Z and mods == Qt.ControlModifier else "redo")
        return True

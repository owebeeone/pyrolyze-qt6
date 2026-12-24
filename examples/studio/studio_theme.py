"""Studio chrome. Keep native controls and child dialogs on the platform palette."""

from __future__ import annotations

VS_CODE_STUDIO_STYLESHEET = """
QStatusBar {
    background-color: #007acc;
    color: white;
    padding: 3px;
    font-size: 9pt;
}

QLabel#studio_title_caption {
    font-weight: bold;
}

QPushButton#studio_title_min,
QPushButton#studio_title_max,
QPushButton#studio_title_close {
    min-width: 28px;
    max-width: 28px;
    min-height: 22px;
    max-height: 22px;
    border: none;
    background-color: transparent;
    font-size: 11pt;
}

QPushButton#studio_title_min:hover,
QPushButton#studio_title_max:hover,
QPushButton#studio_title_close:hover {
    background-color: palette(midlight);
}

QWidget#studio_title_bar {
    background-color: palette(window);
    border-bottom: 1px solid palette(mid);
    min-height: 36px;
    max-height: 36px;
}
"""

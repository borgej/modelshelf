"""A visible marker around whatever has keyboard focus.

Qt's own focus hint disappears under a stylesheet: filter buttons, cards, the
slider and the folder tree looked the same with and without focus. One overlay
draws the same ring around every kind of control. It shows only while the
keyboard is in use, so mouse users never see it.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QRectF, Qt, QTimer
from PySide6.QtGui import QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QApplication, QWidget

from shiboken6 import getCppPointer

from ui import theme

WIDTH = 2
OFFSET = 2            # px between the control and the ring


class _Ring(QWidget):
    def __init__(self, window: QWidget):
        super().__init__(window)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.NoFocus)
        self.hide()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(theme.qc("text"), WIDTH))
        h = WIDTH / 2
        p.drawRoundedRect(QRectF(self.rect()).adjusted(h, h, -h, -h), theme.R_MD + OFFSET, theme.R_MD + OFFSET)
        p.end()


class FocusRing(QObject):
    """Create one per application, after QApplication."""

    def __init__(self, app: QApplication):
        super().__init__(app)
        self._keyboard = False
        self._rings: dict[int, _Ring] = {}
        self._target: QWidget | None = None
        self._later = QTimer(self, singleShot=True, interval=0, timeout=self._place)
        app.focusChanged.connect(self._focus_changed)
        # Listening on the windows, not the application: a Python filter on the
        # application would run for every single event.
        QGuiApplication.instance().focusWindowChanged.connect(self._watch)
        self._watch(app.focusWindow())

    def _watch(self, window):
        if window is not None:
            window.removeEventFilter(self)
            window.installEventFilter(self)

    def eventFilter(self, obj, e):
        t = e.type()
        if t == QEvent.KeyPress:
            if e.key() in (Qt.Key_Tab, Qt.Key_Backtab):
                self._keyboard = True
            if self._keyboard:
                self._later.start()
        elif t == QEvent.MouseButtonPress:
            self._keyboard = False
            self._hide()
        elif self._keyboard and t in (QEvent.Wheel, QEvent.Resize):
            self._later.start()
        return False

    def _focus_changed(self, _old, new):
        self._target = new
        self._later.start() if self._keyboard and new is not None else self._hide()

    def _hide(self):
        for r in self._rings.values():
            r.hide()

    def _ring(self, window: QWidget) -> _Ring:
        key = getCppPointer(window)[0]       # Qt can hand out a new Python object each time
        if key not in self._rings:
            self._rings[key] = _Ring(window)
            window.destroyed.connect(lambda *_: self._rings.pop(key, None))
        return self._rings[key]

    def _place(self):
        w = QApplication.focusWidget()
        self._hide()
        if not self._keyboard or w is None or w.isWindow() or w.visibleRegion().isEmpty() \
                or w.window().windowType() == Qt.Popup:      # an open list marks its own row
            return
        # Only the part that is in view: a control can be half scrolled away.
        seen = w.visibleRegion().boundingRect()
        rect = QRect(w.mapTo(w.window(), seen.topLeft()), seen.size())
        m = OFFSET + WIDTH
        ring = self._ring(w.window())
        ring.setGeometry(rect.adjusted(-m, -m, m, m).intersected(QRect(QPoint(0, 0), w.window().size())))
        ring.raise_()
        ring.show()

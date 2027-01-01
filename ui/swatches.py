"""The filament rack: one swatch per colour in the library, as a filter."""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QAbstractButton, QHBoxLayout, QWidget

from core.colors import ColourGroup, lab
from ui import icons, theme
from ui.widgets import FlowLayout, label

SWATCH = QSize(34, 24)         # a little wider than high, like a printed filament sample
MAX_SWATCHES = 24
EMPTY_OPACITY = 0.25           # colours with nothing left under the other filters


class Swatch(QAbstractButton):
    def __init__(self, group: ColourGroup):
        super().__init__()
        self.group = group
        self.count = group.count
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(SWATCH)
        self.set_count(group.count)

    def set_count(self, n: int):
        self.count = n
        text = f"{self.group.name}, {n} model{'' if n == 1 else 's'}"
        self.setAccessibleName(text)
        self.setToolTip(f"{text}\n{self.group.hex}")
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setOpacity(1.0 if self.count or self.isChecked() else EMPTY_OPACITY)
        r = QRectF(self.rect())
        if self.isChecked():
            p.setPen(QPen(theme.qc("accent"), 2))
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), theme.R_MD, theme.R_MD)
            r.adjust(4, 4, -4, -4)
        else:
            r.adjust(2, 2, -2, -2)
        # The outline keeps black visible on dark and white on light.
        p.setPen(QPen(theme.qc("muted" if self.underMouse() else "border"), 1))
        p.setBrush(QColor(self.group.hex))
        p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), theme.R_SM, theme.R_SM)
        if self.isChecked():
            s = r.height() - 2
            icons.draw(p, "check", QRectF(r.center().x() - s / 2, r.center().y() - s / 2, s, s),
                       "#141414" if lab(self.group.hex)[0] > 55 else "#ffffff")
        p.end()

    def enterEvent(self, e):
        self.update()

    def leaveEvent(self, e):
        self.update()


class FilamentRack(QWidget):
    changed = Signal()

    def __init__(self, after: QWidget, parent=None):
        """`after`: the control that comes before the swatches when tabbing."""
        super().__init__(parent)
        self._after = after
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        title = label("FILAMENT", "h3")
        title.setFixedHeight(SWATCH.height())        # level with the first row of swatches
        row.addWidget(title, 0, Qt.AlignTop)
        box = QWidget()
        self._flow = FlowLayout(box, 2)
        row.addWidget(box, 1)
        self.swatches: list[Swatch] = []
        self._groups: list[ColourGroup] = []
        self.hide()

    def set_groups(self, groups: list[ColourGroup]) -> bool:
        """Show these colours; True if that changed what is filtered on."""
        # Counts change all through a scan; only new colours are worth new buttons.
        if [(g.hex, g.members) for g in groups] == [(g.hex, g.members) for g in self._groups]:
            return False
        before = self.members()
        focused = next((s.group.members for s in self.swatches if s.hasFocus()), frozenset())
        self._groups = groups
        self._flow.clear()
        self.swatches = []
        for g in groups:
            s = Swatch(g)
            s.setChecked(bool(g.members & before))
            s.toggled.connect(lambda _on: self.changed.emit())
            self._flow.addWidget(s)
            s.show()
            self.swatches.append(s)
        self.setVisible(len(groups) > 1)
        for a, b in zip([self._after, *self.swatches], self.swatches):
            QWidget.setTabOrder(a, b)
        again = next((s for s in self.swatches if s.group.members & focused), None)
        if again is not None:
            again.setFocus()
        return self.members() != before

    def members(self) -> set[str]:
        return {m for s in self.swatches if s.isChecked() for m in s.group.members}

    def checked(self) -> list[ColourGroup]:
        return [s.group for s in self.swatches if s.isChecked()]

    def uncheck(self, hex_colour: str | None = None):
        """Switch off one colour, or all of them; signals once."""
        hit = [s for s in self.swatches if s.isChecked() and hex_colour in (None, s.group.hex)]
        for s in hit:
            s.blockSignals(True)
            s.setChecked(False)
            s.blockSignals(False)
        if hit:
            self.changed.emit()

    def set_counts(self, counts: dict[str, int]):
        for s in self.swatches:
            s.set_count(counts.get(s.group.hex, 0))

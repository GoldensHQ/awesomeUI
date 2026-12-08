"""PulseOverlay — the original PySide (QWidget) ripple, restored.

Parented as a *sibling* of the target (not a child) so the target keeps
painting fully underneath; a child widget clips the parent's paintEvent out
of its own rect and makes the button look transparent for the whole animation.
"""

import math

from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from src.gui.theme import ColorThemeManager
from .motion import animate


class PulseOverlay(QWidget):
    def __init__(self, target, origin=None, star=False):
        parent = target.parent()
        if parent is None:
            parent = target
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        if parent is target:
            self.setGeometry(target.rect())
        else:
            pos = target.mapTo(parent, target.rect().topLeft()) if hasattr(target, 'mapTo') else target.rect().topLeft()
            self.setGeometry(pos.x(), pos.y(), target.width(), target.height())
        self.origin = origin if origin is not None else QPointF(self.rect().center())
        self.star = star
        self.progress = 0.0
        self.show()
        self.raise_()
        animate(self, 0.0, 1.0, self._step, duration=650 if star else 440,
                finished=self.deleteLater)

    def _step(self, value):
        self.progress = float(value)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 14, 14)
        p.setClipPath(path)
        color = QColor('#efc674') if self.star else QColor(ColorThemeManager.instance().colors.accent)
        color.setAlpha(round(65 * (1 - self.progress)))
        p.setBrush(color)
        p.setPen(Qt.NoPen)
        radius = max(self.width(), self.height()) * self.progress
        p.drawEllipse(self.origin, radius, radius)
        if self.star:
            p.save()
            p.translate(self.width() / 2, self.height() / 2 - math.sin(self.progress * math.pi) * 7)
            p.rotate(self.progress * 180)
            star = QPainterPath()
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5
                r = 10 if i % 2 == 0 else 4
                point = QPointF(math.cos(a) * r, math.sin(a) * r)
                if i == 0:
                    star.moveTo(point)
                else:
                    star.lineTo(point)
            star.closeSubpath()
            p.setOpacity(1 - self.progress)
            p.setBrush(QColor('#f8d47c'))
            p.drawPath(star)
            p.restore()
            p.setPen(QPen(QColor('#f8d47c'), 1.5))
            for i in range(6):
                angle = i * math.pi / 3 + self.progress * 1.8
                center = self.origin + QPointF(math.cos(angle) * radius * .65,
                                             math.sin(angle) * radius * .65)
                p.drawLine(center + QPointF(-3, 0), center + QPointF(3, 0))
                p.drawLine(center + QPointF(0, -3), center + QPointF(0, 3))


def show_pulse_overlay(target, origin=None, star=False):
    return PulseOverlay(target, origin, star)

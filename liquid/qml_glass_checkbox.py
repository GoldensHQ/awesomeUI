"""QML-backed replacement for ``awesomeui.liquid.controls.GlassCheckBox``.

Lives inside ``awesomeui`` so the UI library stays self-contained: the QML
asset is loaded relative to this module, not from the host application.
"""

import os

from PySide6.QtCore import Qt, Signal, QUrl, QEvent, QTimer
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlContext
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtQuick import QQuickItem
from PySide6.QtWidgets import QWidget

from src.gui.theme import ColorThemeManager


def _qml_dir():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "qml")


class GlassCheckBox(QQuickWidget):
    toggled = Signal(bool)

    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self._text = text
        self._checked = False

        self.setResizeMode(QQuickWidget.SizeViewToRootObject)
        # Keep the widget opaque: a translucent QQuickWidget inside a glass
        # panel renders as fully transparent on several platforms. The clear
        # color is filled with the theme's secondary surface so the checkbox
        # stays visible while blending with the panel.
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setStyleSheet("background: transparent;")
        try:
            from src.gui.theme import ColorThemeManager
            self.setClearColor(QColor(ColorThemeManager.instance().colors.bg_secondary))
        except Exception:
            try:
                self.setClearColor(QColor("#1C1C1E"))
            except Exception:
                pass

        self.setMinimumHeight(32)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)

        self._apply_context()
        qml_path = os.path.join(_qml_dir(), "glass_checkbox.qml")
        self.setSource(QUrl.fromLocalFile(qml_path))

        root = self.rootObject()
        if root is not None:
            root.toggled.connect(self._on_qml_toggled)
            root.setProperty("text", self._text)
            root.setProperty("checked", self._checked)
            try:
                from PySide6.QtWidgets import QApplication
                root.setProperty("reduceMotion", bool(
                    QApplication.instance().property("liquid_reduce_motion")))
            except Exception:
                pass

        ColorThemeManager.instance().theme_changed.connect(self._retheme)

    def _apply_context(self):
        ctx = self.rootContext()
        c = ColorThemeManager.instance().colors
        ctx.setContextProperty("accentColor", c.accent)
        ctx.setContextProperty("trackOffColor", c.bg_tertiary)
        ctx.setContextProperty("textColor", c.text_primary)
        ctx.setContextProperty("focusColor", c.accent)

    def _retheme(self):
        self._apply_context()
        root = self.rootObject()
        if root is not None:
            c = ColorThemeManager.instance().colors
            root.setProperty("accentColor", c.accent)
            root.setProperty("trackOffColor", c.bg_tertiary)
            root.setProperty("textColor", c.text_primary)
            root.setProperty("focusColor", c.accent)

    def _on_qml_toggled(self, checked):
        checked = bool(checked)
        if checked == self._checked:
            return
        self._checked = checked
        self.toggled.emit(checked)

    def isChecked(self):
        return self._checked

    def setChecked(self, checked):
        checked = bool(checked)
        if checked == self._checked:
            root = self.rootObject()
            if root is not None:
                root.setProperty("checked", checked)
            return
        self._checked = checked
        root = self.rootObject()
        if root is not None:
            root.setProperty("checked", checked)
        self.toggled.emit(checked)

    def text(self):
        return self._text

    def setText(self, text):
        self._text = text
        root = self.rootObject()
        if root is not None:
            root.setProperty("text", text)

    def setEnabled(self, enabled):
        super().setEnabled(enabled)

    def _track_item(self):
        root = self.rootObject()
        if root is None:
            return None
        try:
            return root.findChild(QQuickItem, "track")
        except Exception:
            return None

    def _sync_qml_focus(self):
        # QQuickWidget does not always propagate host-window activation into
        # the QML scene, so activeFocus stays stale until the window is
        # deactivated and reactivated. Re-push focus on activation/focus-in.
        if not (self.window() is not None and self.window().isActiveWindow()):
            return
        try:
            from PySide6.QtWidgets import QApplication
            fw = QApplication.instance().focusWidget() if QApplication.instance() else None
        except Exception:
            fw = None
        if fw is not None and fw is not self and not self.isAncestorOf(fw):
            # Don't steal focus from another control.
            return
        track = self._track_item()
        if track is not None:
            try:
                track.forceActiveFocus()
            except Exception:
                pass
        self.update()

    def event(self, event):
        try:
            etype = event.type()
        except Exception:
            etype = None
        if etype in (QEvent.Type.WindowActivate, QEvent.Type.ActivationChange):
            try:
                qw = self.quickWindow()
                if qw is not None:
                    qw.requestActivate()
            except Exception:
                pass
            self.setFocus(Qt.ActiveWindowFocusReason)
            self.update()
            QTimer.singleShot(0, self._sync_qml_focus)
        return super().event(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        try:
            etype = event.type()
        except Exception:
            return
        if etype in (QEvent.Type.ActivationChange,
                     QEvent.Type.WindowActivate,
                     QEvent.Type.WindowDeactivate):
            self.update()
            QTimer.singleShot(0, self._sync_qml_focus)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        QTimer.singleShot(0, self._sync_qml_focus)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self._sync_qml_focus)

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(max(60, 50 + len(self._text) * 7), 32)

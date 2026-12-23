from PySide6.QtCore import QPoint, QRect
from PySide6.QtGui import QRegion

from .motion import animate


def panel_rect(window, anchor, size, edge):
    bounds=window.rect().adjusted(12,12,-12,-12)
    origin=QRect(anchor.mapTo(window,QPoint(0,0)),anchor.size())
    width=min(size.width(),bounds.width())
    height=min(size.height(),bounds.height())
    if edge=='top':
        x,y=origin.left(),origin.bottom()+8
        height=min(height,max(80,bounds.bottom()-y))
    elif edge=='left':
        x,y=origin.right()+8,origin.top()
        width=min(width,max(120,bounds.right()-x))
    elif edge=='right':
        x,y=origin.left()-width-8,origin.top()
    else:
        x,y=origin.left(),origin.top()-height-8
        height=min(height,max(80,origin.top()-bounds.top()-8))
        y=origin.top()-height-8
    x=max(bounds.left(),min(x,bounds.right()-width+1))
    y=max(bounds.top(),min(y,bounds.bottom()-height+1))
    return QRect(x,y,width,height)


def reveal_panel(panel,window,anchor,size,edge):
    for animation in list(getattr(panel,'_liquid_animations',())):
        animation.stop()
        animation.deleteLater()
    if hasattr(panel,'_liquid_animations'):
        panel._liquid_animations.clear()
    panel.hide()
    end=panel_rect(window,anchor,size,edge)
    panel.setGeometry(end)
    panel.frost(end)
    panel.show()
    panel.raise_()
    def step(value):
        amount=max(1,round((panel.width() if edge in ('left','right')else panel.height())*float(value)))
        if edge=='left':
            clip=QRect(0,0,amount,panel.height())
        elif edge=='right':
            clip=QRect(panel.width()-amount,0,amount,panel.height())
        elif edge=='top':
            clip=QRect(0,0,panel.width(),amount)
        else:
            clip=QRect(0,panel.height()-amount,panel.width(),amount)
        panel.setMask(QRegion(clip))
    step(0)
    animate(panel,0.0,1.0,step,duration=220,finished=panel.clearMask)


#: Smallest strip a sheet is worth opening into. The sheet scrolls
#: internally, so it does not need its full preferred height to be usable --
#: it only has to open on the side nearest the button.
MIN_SHEET_HEIGHT=120


def sheet_rect(window,anchor,size):
    from src.gui.window_chrome import DRAG_STRIP_HEIGHT

    origin=QRect(anchor.mapTo(window,QPoint(0,0)),anchor.size())
    width=min(size.width(),window.width()-24)
    top=DRAG_STRIP_HEIGHT+6
    above=max(0,origin.top()-8-top)
    below=max(0,window.height()-origin.bottom()-20)
    # Open above the button whenever the strip above it can host a usable
    # sheet -- the button is the anchor, not the bottom edge of the window.
    # Only fall below when the button sits too close to the top.
    place_below=above<MIN_SHEET_HEIGHT and below>above
    height=min(size.height(),below if place_below else above)
    x=max(12,min(origin.center().x()-width//2,window.width()-width-12))
    y=origin.bottom()+8 if place_below else origin.top()-height-8
    return QRect(x,max(top,y),width,height)


def reveal_sheet(panel,window,anchor,size,*,duration=540,extend_from_button=False):
    from PySide6.QtCore import QEasingCurve
    for animation in list(getattr(panel,'_liquid_animations',())):
        animation.stop()
        animation.deleteLater()
    getattr(panel,'_liquid_animations',set()).clear()
    panel.hide()
    panel.clearMask()
    rect=sheet_rect(window,anchor,size)
    panel.setGeometry(rect)
    origin=QRect(anchor.mapTo(window,QPoint(0,0)),anchor.size())
    # Reveal away from the button: a sheet placed below it unfolds downwards
    # from its top edge, one placed above it grows upwards from its bottom
    # edge. Masking from the bottom unconditionally made every sheet look
    # like it popped up from the bottom of the window.
    from_top=rect.center().y()>=origin.center().y()
    panel.show()
    panel.raise_()
    def step(value):
        # Mask clip instead of a QGraphicsEffect: an effect re-renders the
        # whole panel subtree offscreen on EVERY frame (the apply-review sheet
        # is a scroll area + device render), which made the buttons feel laggy.
        # A mask only limits the paint region, so each frame costs a sliver.
        amount=max(1,round(panel.height()*float(value)))
        if from_top:
            panel.setMask(QRegion(0,0,panel.width(),amount))
        else:
            panel.setMask(QRegion(0,panel.height()-amount,panel.width(),amount))
        panel._flow=float(value)
        panel.update()
    step(0)
    animate(panel,0.0,1.0,step,duration=duration,easing=QEasingCurve.InOutCubic,
            finished=panel.clearMask)

from PySide6.QtWidgets import QGraphicsView,QGraphicsScene,QInputDialog
from PySide6.QtCore import Qt,QPointF,QRectF
from PySide6.QtGui import QPainter,QColor,QPen,QPolygonF,QPixmap
from sypher_core.math2d import V,world_to_screen,mul
from sypher_core.tags_layers import SortingLayerManager
from sypher_physics.components import Collider,BoxCollider2D,Rigidbody2D
from sypher_ui.widgets import Square,Circle,Triangle,UIButton,UIText,UISprite
from sypher_ui.canvas import Canvas,RectTransform
from sypher_runtime.camera import Camera2D
from sypher_scripting.api import Input,Debug
from sypher_scripting.loader import safe

class GameView(QGraphicsView):
    editing = stats = False
    aspect = 0
    def __init__(self,engine):
        super().__init__()
        self.e = engine
        self.setScene(QGraphicsScene(self))
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.center,self.zoom,self.origin = V(0,0),.7,V(0,0)
        self.hits,self.buttons,self.images = [],[],{}
        self.hover,self.pressed = None,None
    def paintEvent(self,event):
        p = QPainter(self.viewport())
        p.setRenderHint(QPainter.Antialiasing)
        try:
            self.draw(p)
        finally:
            p.end()
    def draw(self,p):
        e = self.e
        objects = sorted((g for g in e.scene.objects if g.active_in_hierarchy),key=SortingLayerManager.key)
        cam = next((g.get(Camera2D) for g in objects if g.get(Camera2D)),None)
        w,h = self.viewport().width(),self.viewport().height()
        if not w or not h:
            return
        self.origin = V(w/2,h/2)
        p.fillRect(self.viewport().rect(),QColor('#09090d'))
        if not self.editing and self.aspect:
            w,h = min(w,h*self.aspect),min(h,w/self.aspect)
        area = QRectF(self.origin.x-w/2,self.origin.y-h/2,w,h)
        p.setClipRect(area)
        p.fillRect(area,QColor(cam.background if cam else '#171722'))
        if not self.editing and cam:
            self.center,self.zoom = cam.transform.position,h/max(1,2*cam.orthographic_size)
        z = self.zoom
        def screen(pos):
            return world_to_screen(pos,self.center,self.origin,z)
        if self.editing:
            spacing = max(8,32*z)
            x,y = screen(V(0,0))
            p.setPen(QColor('#373249'))
            for i in range(int(w/spacing)+1):
                a = int(x%spacing+i*spacing)
                p.drawLine(a,0,a,int(h))
            for i in range(int(h/spacing)+1):
                a = int(y%spacing+i*spacing)
                p.drawLine(0,a,int(w),a)
        self.hits,self.buttons = [],[]
        count = 0
        for g in objects:
            if not self.editing and cam and not cam.culling_mask & (1<<g.layer):
                continue
            t = g.transform
            pos = t.position
            rb = g.get(Rigidbody2D)
            if rb and rb.interpolate and e.playing and hasattr(g,'_prev'):
                pos = g._prev.interpolate_to(pos,e.alpha)
            x,y = screen(pos)
            p.save()
            p.translate(x,y)
            p.rotate(-t.rotation)
            p.scale(z*t.scale.x,z*t.scale.y)
            rect = QRectF(-8,-8,16,16)
            sprite = g.get(Square)
            if sprite:
                count += 1
                a,b = sprite.size
                rect = QRectF(-a/2,-b/2,a,b)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(sprite.color))
                p.save()
                if sprite.flip_x:
                    p.scale(-1,1)
                if sprite.texture_guid:
                    self.texture(p,rect,sprite.texture_guid)
                elif isinstance(sprite,Circle):
                    p.drawEllipse(rect)
                elif isinstance(sprite,Triangle):
                    p.drawPolygon(QPolygonF([rect.bottomLeft(),rect.bottomRight(),QPointF(0,-b/2)]))
                else:
                    p.drawRect(rect)
                    if g.compare_tag('Player'):
                        p.fillRect(QRectF(3,-12,10,8),QColor('#392258'))
                p.restore()
            if self.editing or e.source['r_drawcolliders']:
                p.setBrush(Qt.NoBrush)
                for c in g.components:
                    if isinstance(c,Collider):
                        p.setPen(QPen(QColor('#ffd16a' if c.is_trigger else '#44eea9'),0))
                        if isinstance(c,BoxCollider2D):
                            p.drawRect(QRectF(*(c.offset-c.size/2),*c.size))
                        else:
                            p.drawEllipse(QPointF(*c.offset),c.radius,c.radius)
                if self.editing and g.get(Camera2D):
                    a = g.get(Camera2D).orthographic_size
                    p.setPen(QPen(QColor('#b388ff'),0))
                    p.drawRect(QRectF(-a*16/9,-a,2*a*16/9,2*a))
                if self.editing and self.editor.selected is g:
                    p.setPen(QPen(QColor('#ffffff'),0))
                    p.drawRect(rect.adjusted(-3,-3,3,3))
                self.hits.append((p.transform().mapRect(rect),g))
            p.restore()
        for g in objects:
            canvas = g.get(Canvas)
            if canvas:
                p.save()
                if canvas.mode=='WorldSpace':
                    p.translate(*screen(g.transform.position))
                    p.scale(z,z)
                    p.translate(*(-canvas.size/2))
                    size = canvas.size
                else:
                    p.translate(area.topLeft())
                    size = V(w,h)
                count += self.ui(p,g,size)
                p.restore()
        if not self.editing:
            e.batches = count
            if self.stats:
                p.setPen(Qt.white)
                p.drawText(12,int(h)-15,f'{e.fps} FPS   Batches: {count}')
    def texture(self,p,rect,guid):
        if guid not in self.images:
            self.images[guid] = QPixmap(str(self.e.db.resolve(guid)))
        img = self.images[guid]
        p.drawPixmap(rect,img,QRectF(img.rect()))
    def ui(self,p,parent,size):
        count = 0
        for g in parent.children:
            rt = g.get(RectTransform)
            if not rt or not g.active_in_hierarchy:
                continue
            rect = QRectF(*rt.rect(size))
            for c in g.components:
                if isinstance(c,UIButton):
                    self.buttons.append((p.transform().mapRect(rect),c))
                    color = c.pressed if c is self.pressed else c.hover if c is self.hover else c.normal
                    p.fillRect(rect,QColor(color))
                if isinstance(c,UISprite):
                    p.fillRect(rect,QColor(c.color))
                if getattr(c,'texture_guid',''):
                    self.texture(p,rect,c.texture_guid)
                if isinstance(c,UIText):
                    p.setPen(QColor(c.color))
                    font = p.font()
                    font.setPixelSize(int(c.font_size))
                    p.setFont(font)
                    p.drawText(rect,Qt.AlignVCenter|getattr(Qt,'Align'+c.alignment,Qt.AlignCenter),c.text)
            p.save()
            p.translate(rect.topLeft())
            count += 1+self.ui(p,g,V(rect.width(),rect.height()))
            p.restore()
        return count
    def hit(self,event):
        return next((c for r,c in reversed(self.buttons) if r.contains(event.position())),None)
    def mouseMoveEvent(self,event):
        self.hover = self.hit(event)
    def mousePressEvent(self,event):
        self.pressed = self.hit(event)
    def mouseReleaseEvent(self,event):
        if self.pressed and self.hit(event)==self.pressed:
            self.e.source.emit(self.pressed.go,self.pressed.on_click)
        self.pressed = None
    def key(self,event):
        return {Qt.Key_Space:'space',Qt.Key_Left:'left',Qt.Key_Right:'right',Qt.Key_Up:'up',Qt.Key_Down:'down'}.get(event.key(),event.text().lower())
    def keyPressEvent(self,event):
        if event.key()==Qt.Key_QuoteLeft:
            text,ok = QInputDialog.getText(self,'Source Console','>')
            if ok:
                result = safe(self.e.source.command,text)
                Debug.log(result)
                self.window().statusBar().showMessage(str(result),4000) if hasattr(self.window(),'statusBar') else self.setWindowTitle(str(result))
        elif not event.isAutoRepeat():
            k = self.key(event)
            Input.held.add(k)
            Input.down.add(k)
    def keyReleaseEvent(self,event):
        if not event.isAutoRepeat():
            Input.held.discard(self.key(event))
    def focusOutEvent(self,event):
        Input.held.clear()
        Input.down.clear()
        super().focusOutEvent(event)

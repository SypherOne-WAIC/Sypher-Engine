from .game_view import GameView,Qt,V,Square,RectTransform

class SceneView(GameView):
    editing = True
    drag = None
    def __init__(self,editor):
        super().__init__(editor.e)
        self.editor = editor
    def wheelEvent(self,event):
        self.zoom = max(.05,min(8,self.zoom*1.2**(event.angleDelta().y()/120)))
    def mousePressEvent(self,event):
        self.last = event.position()
        self.drag = 'Pan'
        if event.button()==Qt.LeftButton:
            g = next((g for r,g in reversed(self.hits) if r.contains(self.last)),None)
            if g:
                self.editor.select(g)
                self.drag = self.editor.tool.currentText()
    def mouseMoveEvent(self,event):
        if not self.drag:
            return
        d = event.position()-self.last
        v = V(d.x(),-d.y())/self.zoom
        g = self.editor.selected
        if self.drag=='Pan':
            self.center -= v
        elif g:
            t = g.transform
            if self.drag=='Move':
                t.position += v
            elif self.drag=='Rotate':
                t.local_rotation += d.x()
            elif self.drag=='Scale':
                t.local_scale = V(*(max(.01,x) for x in t.local_scale+v*.01))
            elif g.get(RectTransform):
                g.get(RectTransform).size_delta += v
            elif g.get(Square):
                g.get(Square).size += v
        self.last = event.position()
    def mouseReleaseEvent(self,event):
        g = self.editor.selected
        if g and self.drag=='Move' and self.editor.snap.isChecked():
            g.transform.position = V(*(round(x/32)*32 for x in g.transform.position))
        self.drag = None
        self.editor.select(g)

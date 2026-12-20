import json
from PySide6.QtWidgets import *
from PySide6.QtGui import QPen,QColor
from sypher_runtime.animation import Animator,AnimationPlayer
from sypher_scripting.loader import safe

class AnimationPanel(QWidget):
    def __init__(self,ed,graph=False):
        super().__init__()
        self.ed,self.graph = ed,graph
        layout = QVBoxLayout(self)
        self.scene = QGraphicsScene(self)
        layout.addWidget(QGraphicsView(self.scene))
        self.text = QPlainTextEdit()
        layout.addWidget(self.text)
        b = QPushButton('Apply states and transitions' if graph else 'Apply keyframes [seconds, value]')
        b.clicked.connect(lambda:safe(self.apply))
        layout.addWidget(b)
    def display(self,g):
        self.scene.clear()
        self.c = g and g.get(Animator if self.graph else AnimationPlayer)
        self.text.setPlainText(json.dumps(self.c.fields(),indent=2) if self.c else 'Add '+('Animator' if self.graph else 'AnimationPlayer')+' in Inspector')
        if not self.c:
            return
        pen = QPen(QColor('#B388FF'),2)
        def label(x,y,s):
            t = self.scene.addText(s)
            t.setPos(x,y)
            t.setDefaultTextColor(QColor('#ffffff'))
        if self.graph:
            positions = {key:i*150 for i,key in enumerate(self.c.states)}
            for key,x in positions.items():
                self.scene.addRect(x,0,105,36,pen)
                label(x+4,4,key)
            for t in self.c.transitions:
                a,b = positions[t['from']],positions[t['to']]
                self.scene.addLine(a+52,36,b+52,36,pen)
                label((a+b)/2+30,38,t['param']+(' →' if a<b else ' ←'))
        else:
            for i,(name,clip) in enumerate(self.c.clips.items()):
                y = i*36
                label(-100,y-12,name)
                self.scene.addLine(0,y,420,y,pen)
                for sec,val in clip['keys']:
                    self.scene.addEllipse(sec*120,y-4,8,8,pen)
                    label(sec*120,y+4,str(val))
    def apply(self):
        if self.c:
            data = json.loads(self.text.toPlainText())
            for k in self.c.fields():
                setattr(self.c,k,data[k])
            self.ed.select(self.c.go)

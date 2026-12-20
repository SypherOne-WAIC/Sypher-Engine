from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QTimer
from sypher_runtime.engine_loop import Engine,Camera2D
from sypher_ui.canvas import Canvas,RectTransform
from sypher_ui.widgets import Square,Circle,Triangle,UIText,UIButton,UISprite
from sypher_scripting.loader import safe
from .scene_view import SceneView
from .game_view import GameView
from .script_editor import Scripts
from .console_panel import Console
from .project_panel import Project
from .hierarchy_panel import Hierarchy
from .inspector_panel import Inspector
from .animation_panels import AnimationPanel
from .package_manager import Packages
from .build_window import Build

class EditorMainWindow(QMainWindow):
    def __init__(self,root):
        super().__init__()
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.e,self.selected = Engine(root),None
        self.resize(1440,900)
        self.setWindowTitle('Sypher Engine  /  '+self.e.config['name'])
        self.setDockNestingEnabled(True)
        self.docks = {}
        self.frames = 0
        self.sceneview,self.game = SceneView(self),GameView(self.e)
        self.console,self.scripts = Console(self),Scripts(self)
        self.inspector,self.hierarchy = Inspector(self),Hierarchy(self)
        self.assets = Project(self)
        self.anim,self.graph = AnimationPanel(self),AnimationPanel(self,True)
        menu = self.menuBar()
        file = menu.addMenu('File')
        file.addAction('Save',self.save,'Ctrl+S')
        file.addAction('Build',lambda:self.panel('Build'))
        create = menu.addMenu('GameObject')
        for kind in [None,Square,Circle,Triangle,Camera2D,Canvas,UIText,UIButton,UISprite]:
            create.addAction(kind.__name__ if kind else 'Empty',lambda checked=False,k=kind:self.create(k))
        create.addAction('Delete selected',self.delete)
        windows = menu.addMenu('Window')
        def dock(title,widget,area,tab=None):
            d = self.docks[title] = QDockWidget(title,self)
            d.setWidget(widget)
            self.addDockWidget(area,d)
            if tab:
                self.tabifyDockWidget(self.docks[tab],d)
            windows.addAction(title,lambda checked=False,t=title:self.panel(t))
        dock('Hierarchy',self.hierarchy,Qt.LeftDockWidgetArea)
        dock('Scene',self.sceneview,Qt.RightDockWidgetArea)
        self.splitDockWidget(self.docks['Hierarchy'],self.docks['Scene'],Qt.Horizontal)
        dock('Inspector',self.inspector,Qt.RightDockWidgetArea)
        self.splitDockWidget(self.docks['Scene'],self.docks['Inspector'],Qt.Horizontal)
        for title,w in [('Game',self.game),('Script Editor',self.scripts)]:
            dock(title,w,Qt.RightDockWidgetArea,'Scene')
        dock('Project',self.assets,Qt.BottomDockWidgetArea)
        for title,w in [('Console',self.console),('Animation',self.anim),('Animator',self.graph),('Package Manager',Packages(self)),('Build',Build(self))]:
            dock(title,w,Qt.BottomDockWidgetArea,'Project')
        self.resizeDocks([self.docks[k] for k in ['Hierarchy','Scene','Inspector']],[220,880,330],Qt.Horizontal)
        self.resizeDocks([self.docks['Project']],[220],Qt.Vertical)
        self.panel('Scene')
        self.panel('Project')
        bar = self.addToolBar('Tools')
        self.tool = QComboBox()
        self.tool.addItems(['Move','Rotate','Scale','Rect'])
        self.snap = QCheckBox('Snap  ')
        bar.addWidget(self.tool)
        bar.addWidget(self.snap)
        for name,fn in [('▶ Play',self.play),('Pause',self.pause),('Step',self.step),('■ Stop',self.stop)]:
            bar.addAction(name,lambda checked=False,f=fn:safe(f))
        aspect = QComboBox()
        aspect.addItems(['Free','1920 × 1080','800 × 600','1080 × 1920'])
        aspect.currentIndexChanged.connect(lambda i:setattr(self.game,'aspect',[0,16/9,4/3,9/16][i]))
        bar.addWidget(aspect)
        stats = QCheckBox('Stats')
        stats.toggled.connect(lambda v:setattr(self.game,'stats',v))
        bar.addWidget(stats)
        self.select(self.e.scene.find('Player'))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(16)
        QTimer.singleShot(0,self.initial_layout)
    def initial_layout(self):
        self.resizeDocks([self.docks["Scene"],self.docks["Project"]],[int(self.height()*.67),int(self.height()*.24)],Qt.Vertical)
    def panel(self,k):
        self.docks[k].show()
        self.docks[k].raise_()
    def save(self):
        if not self.e.playing:
            self.e.save()
            self.statusBar().showMessage('Scene saved',2000)
    def select(self,g):
        self.selected = g
        self.hierarchy.refresh()
        self.inspector.display(g)
        for a in [self.anim,self.graph]:
            safe(a.display,g)
    def create(self,k):
        parent = None
        if k in (UIText,UIButton,UISprite):
            parent = next((g for g in self.e.scene.objects if g.get(Canvas)),None)
            if not parent:
                parent = self.e.scene.create('Canvas')
                parent.add(Canvas())
        g = self.e.scene.create(k.__name__ if k else 'Empty',parent)
        if parent:
            g.add(RectTransform())
        if k:
            g.add(k())
        self.select(g)
    def delete(self):
        if self.selected and not self.e.playing:
            self.e.scene.remove(self.selected)
            self.select(None)
    def play(self):
        self.e.play()
        self.e.paused = False
        self.panel('Game')
        self.game.setFocus()
        self.select(self.selected)
    def pause(self):
        self.e.paused = not self.e.paused
    def step(self):
        self.e.paused = True
        self.e.tick(True)
    def stop(self):
        key = self.selected and self.selected.guid
        self.e.stop()
        self.select(self.e.scene.find(key))
        self.panel('Scene')
    def update_frame(self):
        safe(self.e.tick)
        self.frames += 1
        if self.frames%8==0:
            if self.selected and self.selected not in self.e.scene.objects:
                self.select(self.e.scene.find(self.selected.guid))
            if self.hierarchy.signature!=self.hierarchy.state():
                self.hierarchy.refresh()
            self.inspector.live()
        self.sceneview.viewport().update()
        self.game.viewport().update()
    def closeEvent(self,event):
        self.timer.stop()
        self.e.stop()
        super().closeEvent(event)

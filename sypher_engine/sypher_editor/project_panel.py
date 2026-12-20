from pathlib import Path
import shutil,re
from PySide6.QtWidgets import *
from sypher_core.serialization import write,encode_tree
from sypher_core.ecs import SceneManager
from sypher_core.math2d import V
from sypher_runtime.demo_builder import BASE
from sypher_scripting.loader import safe

class Project(QWidget):
    def __init__(self,ed):
        super().__init__()
        self.ed = ed
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(['Assets','GUID'])
        self.tree.itemDoubleClicked.connect(lambda i,c:safe(self.open,i))
        layout = QVBoxLayout(self)
        bar = QHBoxLayout()
        for name in ['Script','Prefab','Material','Scene','Import','Copy GUID','Refresh']:
            b = QPushButton(name)
            b.clicked.connect(lambda checked=False,n=name:safe(self.make,n))
            bar.addWidget(b)
        layout.addLayout(bar)
        layout.addWidget(self.tree)
        self.refresh()
    def refresh(self):
        self.tree.clear()
        db = self.ed.e.db
        db.scan()
        folders = {db.root:self.tree}
        for path in sorted(db.root.rglob('*')):
            if path.is_dir() and path.name not in ('build','__pycache__') and path.parent in folders:
                folders[path] = QTreeWidgetItem(folders[path.parent],[path.name])
        for guid,path in db.paths.items():
            if path.parent in folders:
                QTreeWidgetItem(folders[path.parent],[path.name,guid])
        self.tree.setColumnWidth(0,240)
    def make(self,action):
        ed = self.ed
        root = ed.e.root
        if action=='Copy GUID':
            if self.tree.currentItem():
                QApplication.clipboard().setText(self.tree.currentItem().text(1))
            return
        if action=='Import':
            src = QFileDialog.getOpenFileName(self,'Import')[0]
            if src:
                path = Path(src)
                folder = 'Audio' if path.suffix.lower() in ('.wav','.ogg','.mp3') else 'Scripts' if path.suffix=='.py' else 'Sprites'
                shutil.copy2(path,root/folder/path.name)
        elif action!='Refresh':
            name,ok = QInputDialog.getText(self,action,'Name')
            if not ok or not re.fullmatch(r'[A-Za-z_]\w*',name):
                return
            if action=='Script':
                path = root/'Scripts'/(name+'.py')
                with path.open('x',encoding='utf8') as f:
                    f.write(BASE+f'class {name}(SypherBehaviour):\n    def Start(self):\n        Debug.log(self.go.name)\n')
                ed.scripts.open(path)
            elif action=='Prefab' and ed.selected:
                write(root/'Prefabs'/(name+'.prefab'),encode_tree(ed.selected))
            elif action=='Material':
                write(root/'PhysicsMaterials'/(name+'.physmat'),dict(friction=.6,bounciness=.2))
            elif action=='Scene':
                write(root/'Scenes'/(name+'.sypher_scene'),[])
        self.refresh()
    def open(self,i):
        ed = self.ed
        if not i.text(1):
            return
        path = ed.e.db.resolve(i.text(1))
        if path.suffix=='.sypher_scene':
            ed.stop()
            ed.e.save()
            ed.e.scene = SceneManager.load(path)
            ed.e.path = path
            ed.e.config['scene'] = path.relative_to(ed.e.root).as_posix()
            ed.select(None)
        elif path.suffix=='.prefab':
            ed.select(ed.e.spawn(i.text(1),V(0,0)))
        elif path.suffix in ('.py','.physmat'):
            ed.scripts.open(path)

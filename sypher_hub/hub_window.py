from pathlib import Path
from datetime import datetime
import shutil
from PySide6.QtWidgets import *
from PySide6.QtGui import QPainter,QColor,QFont,QDesktopServices
from PySide6.QtCore import QUrl,Qt
from sypher_editor.main_window import EditorMainWindow
from sypher_runtime.demo_builder import create_project
from sypher_core.serialization import read,write

class Hub(QWidget):
    def __init__(self):
        super().__init__()
        self.resize(880,600)
        self.setWindowTitle('Sypher Engine • HUB')
        self.path = Path.home()/'.sypher_engine/hub_config.json'
        self.path.parent.mkdir(exist_ok=True)
        self.cfg = read(self.path) if self.path.exists() else dict(projects=[],links={})
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('<h1>Sypher Engine  /  HUB</h1>'))
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(['Recent projects','Version','Modified','Path'])
        self.tree.itemDoubleClicked.connect(lambda i,c:self.open(Path(i.text(3))))
        layout.addWidget(self.tree)
        for row in [[('New project',self.new),('Browse',self.browse),('Remove',self.remove)],[(n,lambda n=n:self.link(n)) for n in ('VK','Telegram','Discord','GitHub','YouTube')]+[('Settings',self.settings)]]:
            bar = QHBoxLayout()
            layout.addLayout(bar)
            for name,fn in row:
                b = QPushButton(name)
                b.clicked.connect(lambda checked=False,f=fn:f())
                bar.addWidget(b)
        layout.addSpacing(120)
        self.refresh()
    def paintEvent(self,event):
        p = QPainter(self)
        p.setPen(QColor(179,136,255,52))
        p.setFont(QFont('Arial',72,QFont.Bold))
        p.drawText(self.rect(),Qt.AlignBottom|Qt.AlignRight,'sypher one')
        p.end()
    def refresh(self):
        write(self.path,self.cfg)
        self.tree.clear()
        for path in self.cfg['projects']:
            f = Path(path)/'project.json'
            if f.exists():
                data = read(f)
                QTreeWidgetItem(self.tree,[data['name'],data['version'],datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M'),path])
        for i in range(3):
            self.tree.resizeColumnToContents(i)
    def new(self):
        name,ok = QInputDialog.getText(self,'Create','Project name')
        if not ok or not name or Path(name).name!=name or name=='..':
            return
        template,ok = QInputDialog.getItem(self,'Template','Choose',['2D Demo','2D Empty'],0,False)
        folder = QFileDialog.getExistingDirectory(self,'Parent directory') if ok else ''
        if folder:
            try:
                self.open(create_project(Path(folder)/name,template=='2D Demo'))
            except Exception as exc:
                QMessageBox.warning(self,'Create',str(exc))
    def browse(self):
        path = QFileDialog.getOpenFileName(self,'Open','','Project (project.json)')[0]
        if path:
            self.open(Path(path).parent)
    def open(self,root):
        try:
            self.editor = EditorMainWindow(root)
        except Exception as exc:
            QMessageBox.warning(self,'Open',str(exc))
            return
        paths = self.cfg['projects']
        self.cfg['projects'] = [str(root)]+[p for p in paths if p!=str(root)]
        self.refresh()
        self.editor.show()
        self.hide()
        self.editor.destroyed.connect(self.show)
    def remove(self):
        i = self.tree.currentItem()
        if not i:
            return
        path = i.text(3)
        ask = QMessageBox(self)
        ask.setText('Remove project from list?\n'+path)
        ask.setStandardButtons(QMessageBox.Yes|QMessageBox.Cancel)
        check = QCheckBox('Also permanently delete this directory and all files')
        ask.setCheckBox(check)
        if ask.exec()==QMessageBox.Yes:
            if check.isChecked() and (Path(path)/'project.json').is_file() and Path(path).resolve() not in (Path.home(),Path(path).resolve().parent):
                shutil.rmtree(path)
            self.cfg['projects'].remove(path)
            self.refresh()
    def settings(self):
        name,ok = QInputDialog.getItem(self,'Links','Network',['VK','Telegram','Discord','GitHub','YouTube'],0,False)
        if ok:
            self.link(name,True)
    def link(self,name,edit=False):
        url = self.cfg['links'].get(name,'')
        if not url or edit:
            url,ok = QInputDialog.getText(self,name,'HTTPS URL',text=url)
            if ok and url.startswith('https://'):
                self.cfg['links'][name] = url
                self.refresh()
        else:
            QDesktopServices.openUrl(QUrl(url))

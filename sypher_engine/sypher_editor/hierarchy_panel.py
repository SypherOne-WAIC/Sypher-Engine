from PySide6.QtWidgets import *
from PySide6.QtCore import Qt

class Hierarchy(QWidget):
    def __init__(self,ed):
        super().__init__()
        self.ed = ed
        self.search = QLineEdit(placeholderText='Search hierarchy')
        self.tree = QTreeWidget(headerHidden=True)
        layout = QVBoxLayout(self)
        layout.addWidget(self.search)
        layout.addWidget(self.tree)
        self.tree.itemClicked.connect(lambda i,c:ed.select(i.go))
        self.tree.itemChanged.connect(lambda i,c:setattr(i.go,'active_self',i.checkState(0)==Qt.Checked))
        self.search.textChanged.connect(self.refresh)
        self.signature = None
    def refresh(self):
        self.tree.blockSignals(True)
        self.tree.clear()
        q = self.search.text().lower()
        def add(g,parent):
            i = QTreeWidgetItem(parent,[g.name+(' (Clone)' if g.is_clone else '')])
            i.go = g
            i.setCheckState(0,Qt.Checked if g.active_self else Qt.Unchecked)
            for child in g.children:
                add(child,i)
            i.setHidden(q not in g.name.lower() and all(i.child(j).isHidden() for j in range(i.childCount())))
            if self.ed.selected is g:
                self.tree.setCurrentItem(i)
        for g in self.ed.e.scene.objects:
            if not g.parent:
                add(g,self.tree)
        self.tree.expandAll()
        self.tree.blockSignals(False)
        self.signature = self.state()
    def state(self):
        return [(g.guid,g.name,g.active_self) for g in self.ed.e.scene.objects]

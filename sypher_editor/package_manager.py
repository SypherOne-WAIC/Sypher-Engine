from PySide6.QtWidgets import *
from PySide6.QtCore import Qt

class Packages(QWidget):
    def __init__(self,ed):
        super().__init__()
        layout = QVBoxLayout(self)
        for name in ['Physics','Animation','Scripts','Audio']:
            b = QCheckBox(name)
            b.setChecked(ed.e.enabled(name))
            b.toggled.connect(lambda value,n=name:ed.e.config['packages'].__setitem__(n,value))
            layout.addWidget(b)
        layout.addWidget(QLabel('Layer collision matrix • applies on next Play'))
        grid = QTableWidget(32,32)
        matrix = ed.e.config['matrix']
        for i in range(32):
            grid.setColumnWidth(i,28)
            for j in range(32):
                item = QTableWidgetItem()
                item.setCheckState(Qt.Checked if matrix[i][j] else Qt.Unchecked)
                grid.setItem(i,j,item)
        def changed(item):
            i,j = item.row(),item.column()
            matrix[i][j] = matrix[j][i] = item.checkState()==Qt.Checked
            grid.item(j,i).setCheckState(item.checkState())
        grid.itemChanged.connect(changed)
        layout.addWidget(grid)

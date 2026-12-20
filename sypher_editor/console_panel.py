from PySide6.QtWidgets import *
from PySide6.QtGui import QColor
from sypher_scripting.api import Debug
from sypher_scripting.loader import safe

class Console(QWidget):
    def __init__(self,editor):
        super().__init__()
        self.log = QTextEdit(readOnly=True)
        line = QLineEdit(placeholderText='> Source command')
        layout = QVBoxLayout(self)
        layout.addWidget(self.log)
        layout.addWidget(line)
        def run():
            Debug.log(safe(editor.e.source.command,line.text()))
            line.clear()
        line.returnPressed.connect(run)
        Debug.sink = staticmethod(self.append)
        Debug.log('Sypher Engine ready')
    def append(self,level,text):
        self.log.setTextColor(QColor(dict(Info='#E6E6F0',Warning='#FFB703',Error='#FF4D6D')[level]))
        self.log.moveCursor(self.log.textCursor().MoveOperation.End)
        self.log.insertPlainText(f'[{level}] {text}\n')

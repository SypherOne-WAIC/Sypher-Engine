import ast,keyword,re,json
from PySide6.QtWidgets import *
from PySide6.QtGui import QSyntaxHighlighter,QColor,QFont
from sypher_scripting.behaviour import Script
from sypher_scripting.loader import safe

class PythonHighlight(QSyntaxHighlighter):
    def highlightBlock(self,text):
        for m in re.finditer(r'''#.*|"[^"]*"|'[^']*'|\b\w+\b''',text):
            s = m.group()
            color = '#B388FF' if keyword.iskeyword(s) else '#59e0c3' if s[0].isupper() else '#ffcf88' if s[0] in "'\"" else '#8e8ea0' if s.startswith('#') else '#e6e6f0'
            self.setFormat(m.start(),len(s),QColor(color))

class Code(QWidget):
    def __init__(self,path):
        super().__init__()
        self.path = path
        self.text = QPlainTextEdit()
        numbers = QPlainTextEdit(readOnly=True)
        numbers.setFixedWidth(56)
        layout = QHBoxLayout(self)
        from PySide6.QtCore import Qt
        for edit in (numbers,self.text):
            edit.setLineWrapMode(QPlainTextEdit.NoWrap)
            edit.setFont(QFont('Monospace',10))
            layout.addWidget(edit)
        numbers.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.text.verticalScrollBar().valueChanged.connect(numbers.verticalScrollBar().setValue)
        self.text.blockCountChanged.connect(lambda n:numbers.setPlainText('\n'.join(map(str,range(1,n+1)))))
        self.highlighter = PythonHighlight(self.text.document())
        self.text.setPlainText(path.read_text(encoding='utf8'))

class Scripts(QWidget):
    def __init__(self,ed):
        super().__init__()
        self.ed = ed
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        for action in ['Check','Save','Save + Attach to selected']:
            b = QPushButton(action)
            b.clicked.connect(lambda checked=False,a=action:safe(self.run,a))
            layout.addWidget(b)
    def open(self,path):
        for i in range(self.tabs.count()):
            if self.tabs.widget(i).path==path:
                self.tabs.setCurrentIndex(i)
                break
        else:
            self.tabs.setCurrentIndex(self.tabs.addTab(Code(path),path.name))
        self.ed.panel('Script Editor')
    def run(self,action):
        page = self.tabs.currentWidget()
        if not page:
            return
        text,path = page.text.toPlainText(),page.path
        if path.suffix=='.py':
            compile(ast.parse(text),str(path),'exec')
        else:
            json.loads(text)
        if action!='Check':
            path.write_text(text,encoding='utf8')
        if 'Attach' in action and self.ed.selected and path.suffix=='.py':
            guid = self.ed.e.db.register(path)
            self.ed.selected.add(Script(script_guid=guid))
            self.ed.select(self.ed.selected)
        self.ed.statusBar().showMessage('OK • '+path.name,2500)

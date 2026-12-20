import argparse
from pathlib import Path
from PySide6.QtWidgets import QApplication
from sypher_editor.theme import STYLE
from sypher_editor.main_window import EditorMainWindow
from sypher_hub.hub_window import Hub

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path)
    path = parser.parse_args().project
    app = QApplication([])
    app.setStyleSheet(STYLE)
    window = EditorMainWindow(path.parent if path.is_file() else path) if path else Hub()
    window.show()
    raise SystemExit(app.exec())

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from sypher_runtime.engine_loop import Engine
from sypher_editor.game_view import GameView

if __name__ == '__main__':
    app = QApplication([])
    base = Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
    engine = Engine(base/'data')
    window = GameView(engine)
    window.setWindowTitle(engine.config['name'])
    window.resize(1152,648)
    window.show()
    engine.play()
    timer = QTimer()
    timer.timeout.connect(lambda: (engine.tick(),window.viewport().update()))
    timer.start(16)
    raise SystemExit(app.exec())

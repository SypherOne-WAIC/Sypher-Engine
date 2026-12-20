import sys,shutil,subprocess,tempfile,importlib.util,re
from pathlib import Path
from PySide6.QtWidgets import *
from sypher_core.serialization import read,write
from sypher_scripting.loader import safe

def export(engine,parent,scene,freeze=True):
    engine.save()
    name = engine.config['name']
    if not re.fullmatch(r'[\w .-]+',name) or name.strip('. ')=='' or name.startswith('-'):
        raise ValueError('Invalid build name')
    out = Path(parent)/name
    if out.exists() and any(out.iterdir()):
        raise FileExistsError('Choose an empty destination: '+str(out))
    out.mkdir(parents=True,exist_ok=True)
    base = Path(__file__).resolve().parents[1]
    data = out/'data'
    data.mkdir()
    for folder in 'Scenes Scripts Prefabs Sprites Animations Audio PhysicsMaterials UI'.split():
        src = engine.root/folder
        if src.exists():
            if src.resolve() in out.resolve().parents:
                raise ValueError('Cannot build inside assets')
            shutil.copytree(src,data/folder,ignore=shutil.ignore_patterns('__pycache__'))
    write(data/'project.json',dict(engine.config,scene=scene))
    if freeze and importlib.util.find_spec('PyInstaller'):
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run([sys.executable,'-m','PyInstaller','--onefile','--windowed','--noconfirm','--distpath',str(out),'--workpath',work,'--specpath',work,'--name',name,str(base/'runtime_launcher.py')],cwd=base)
            if result.returncode==0:
                return 'Standalone: '+str(out)
    for package in base.glob('sypher_*'):
        if package.is_dir() and package.name not in ('sypher_hub','sypher_editor'):
            shutil.copytree(package,out/package.name,ignore=shutil.ignore_patterns('__pycache__'))
    (out/'sypher_editor').mkdir()
    for f in ['__init__.py','game_view.py']:
        shutil.copy2(base/'sypher_editor'/f,out/'sypher_editor'/f)
    shutil.copy2(base/'runtime_launcher.py',out)
    (out/'requirements.txt').write_text('PySide6>=6.8\npymunk>=7.1,<8\npygame>=2.6\n')
    (out/'run_game.bat').write_text('@echo off\ncd /d "%~dp0"\npython runtime_launcher.py\n')
    launch = out/'run_game.sh'
    launch.write_text('#!/bin/sh\ncd "$(dirname "$0")"\nexec python3 runtime_launcher.py\n')
    launch.chmod(0o755)
    return 'Python runtime (pip install -r requirements.txt): '+str(out)

class Build(QWidget):
    def __init__(self,ed):
        super().__init__()
        layout = QVBoxLayout(self)
        self.ed = ed
        self.scene = QComboBox()
        self.path = QLineEdit(str(ed.e.root/'build'))
        self.freeze = QCheckBox('PyInstaller • standalone')
        self.freeze.setChecked(True)
        folder = QPushButton('Output directory')
        folder.clicked.connect(lambda:self.path.setText(QFileDialog.getExistingDirectory(self) or self.path.text()))
        build = QPushButton('Build Game')
        build.clicked.connect(lambda:safe(self.run))
        for w in [QLabel('Startup scene'),self.scene,folder,self.path,self.freeze,build]:
            layout.addWidget(w)
    def showEvent(self,event):
        self.scene.clear()
        self.scene.addItems([p.relative_to(self.ed.e.root).as_posix() for p in (self.ed.e.root/'Scenes').glob('*.sypher_scene')])
        self.scene.setCurrentText(self.ed.e.config['scene'])
    def run(self):
        self.ed.stop()
        msg = export(self.ed.e,self.path.text(),self.scene.currentText(),self.freeze.isChecked())
        QMessageBox.information(self,'Build',msg)

from pathlib import Path
from uuid import uuid4
from .serialization import read,write

class AssetDatabase:
    def __init__(self,root):
        self.root = Path(root)
        self.scan()
    def scan(self):
        self.paths = {}
        for path in self.root.rglob('*'):
            if path.is_file() and path.suffix not in ('.meta','.tmp','.pyc') and path.name!='project.json' and 'build' not in path.relative_to(self.root).parts:
                self.register(path)
    def register(self,path):
        path = Path(path)
        meta = Path(str(path)+'.meta')
        if not meta.exists() or self.paths.get(read(meta)['guid'],path)!=path:
            write(meta,dict(guid=uuid4().hex,asset_type=path.suffix[1:],import_settings={}))
        key = read(meta)['guid']
        self.paths[key] = path
        return key
    def resolve(self,key):
        return self.paths.get(key) or next((p for p in self.paths.values() if p.stem==key),None)

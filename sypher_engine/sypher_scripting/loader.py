import traceback,inspect,types
from .behaviour import SypherBehaviour
from .api import Debug
from .decorators import fields

def safe(fn,*args):
    try:
        return fn(*args)
    except (Exception,SystemExit):
        Debug.log_error(traceback.format_exc())

def load(component,engine):
    path = engine.db.resolve(component.script_guid)
    module = types.ModuleType(path.stem)
    module.__file__ = str(path)
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'),vars(module))
    cls = next(c for c in vars(module).values() if inspect.isclass(c) and issubclass(c,SypherBehaviour) and c!=SypherBehaviour)
    obj = cls(component.go,engine)
    for name,f in fields(cls).items():
        setattr(obj,name,component.values.get(name,f.default))
    component._instance = obj
    return obj
